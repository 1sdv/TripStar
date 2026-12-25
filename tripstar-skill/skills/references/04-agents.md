# 04 · 多智能体编排（`agents/trip_planner_agent.py`，1134 行）

## 1. 结构

`MultiAgentTripPlanner`（`__init__` 时构建，单例 `get_trip_planner_agent()` / `reset_trip_planner_agent()`）：

| 成员 | 说明 |
|---|---|
| `self.llm` | `get_llm()` 返回的 `DirectOpenAILLM` |
| `self.map_provider` | `get_map_provider()` → `"amap"` 或 `"google"`（本 skill 只实现 amap） |
| `self._query_map` | 根据地图供应商调用天气与酒店 REST 服务 |
| `self.planner_agent` | `SimpleAgent("行程规划专家", llm, PLANNER_AGENT_PROMPT)`，**不挂工具** |

景点搜索**不再走 Agent**（`ATTRACTION_AGENT_PROMPT = ""` 已弃用），改为直接调用小红书的 `search_xhs_attractions()`。

## 2. 地图查询

传入城市查询天气，额外传入住宿偏好时查询酒店。请求由后端直接发起，规划智能体接收查询结果。

## 3. 规划提示词（`PLANNER_AGENT_PROMPT`）

输出必须是单个 JSON 对象，字段与 `TripPlan` 对齐，并在提示词里给出完整示例。硬性要求（原文要点）：

1. `weather_info` 必须覆盖每一天，每条带 `city`；温度必须是纯数字（不带 `°C`）。
2. 每天 2–3 个景点（城际移动日 1–2 个）；每天必须含早/中/晚三餐。
3. **budget 与价格字段必须是纯数字**，禁止 `30+54+120=324`、禁止 `"324元"`（提示词里明确标注"违反将导致系统崩溃"）。
4. 预约字段 `reservation_required` / `reservation_tips` 若上游提供必须原样保留。
5. **不要在 JSON 里写 `image_url`**——图片由前端按景点名去小红书取。
6. 多城市：每个 day 必须有 `city`；切换当天 `is_transfer_day: true` 且 `transfer_info` **只给交通方式与大致时长**，
   严禁编造车次/班次/具体时刻；`cities` 列出全部途经城市；`budget.total_inter_city_transport` 统计城际交通。

## 4. 主流程 `plan_trip(request, progress_callback)`

```
cities = request.cities（TripRequest.normalize_cities 已保证非空）
_lang_hint = 非中文时追加 " Please respond in English/…"
for idx, city_stay in enumerate(cities):
    progress_base = int(10 + idx/total*65)
    progress_step = max(int(65/total/3), 3)

    [1] attraction_search → search_xhs_attractions(city, keywords, lang)   ← asyncio.to_thread
        keywords = 去重合并旅行偏好，默认“景点”
    [2] weather_search    → _query_map(city)
    [3] hotel_search      → _query_map(city, accommodation)
planner_response = await _run_planner_with_retry(request, all_attractions, all_weather, all_hotels, memory_snippet)
trip_plan = _parse_response(planner_response, request)
补全 trip_plan.cities（LLM 常漏）；单城市时补全每个 day.city
```

`_emit_progress` 兼容同步/异步 `progress_callback`（返回 coroutine 时 await）。

### `_build_planner_query()`

把"城市天数分配 + 起止日期 + 交通 + 住宿 + 偏好 + 每城市的景点/天气/酒店原始文本 + 额外要求 + 语言要求"
拼成一段自然语言提示，末尾附 7 条要求（每天 2–3 景点、三餐、每天一个具体酒店、考虑距离、返回完整 JSON、
经纬度要真实、信息不足时用保守建议补齐而不要输出"无法查询"）。多城市再追加 6 条多城市要求。
`memory_snippet`（用户历史偏好）存在时插在基本信息之后，并要求"在景点选择、餐饮、住宿、行程节奏中体现"。

### `_run_planner_with_retry()`

```python
timeout = int(os.getenv("TRIP_PLANNER_TIMEOUT", "180"))
try:  await asyncio.to_thread(planner_agent.run, query, timeout=timeout, temperature=0.2)
except Exception as exc:
    if "timeout" not in str(exc).lower() and "timed out" not in ...: raise
    # 追加"信息不足就用保守建议补齐，但必须输出完整合法 JSON"后重试一次
```

## 5. JSON 解析与修复流水线（`_parse_response`）

这是本项目"抗 LLM 输出污染"的核心，按顺序尝试 6 个候选，全部失败才动用 LLM 修复：

```
① 提取 JSON 文本：```json … ``` → ``` … ``` → 第一个 { 到最后一个 } → 否则 ValueError
② _sanitize_json_str：去 ``` 包裹、去 // 与 /* */ 注释、去控制字符、修尾逗号 `,]`/`,}`、
   中文引号 “”→'、‘’→'、全角冒号→:、全角逗号→,、
   修算术表达式 `"total_attractions": 30+54+120=324` → 取等号后结果（无等号则受限 eval）
③ 候选集：基础清理 / _fix_unescaped_quotes（字符串内未转义 " 改 '）/ _repair_truncated_json /
   二者的组合 / 正则 `\{[\s\S]*\}` 提取后再修 / 正则+截断修复
④ 依次 json.loads → TripPlan(**data)，首个成功即返回
⑤ 全失败 → _llm_repair_json()（送 head 500 + tail 2000 字符，temperature=0，max_tokens=1500）再解析
⑥ 仍失败 → ValueError("行程 JSON 解析失败: …")
```

`_repair_truncated_json()` 三步骤：闭合未终止字符串 → 反复剥掉尾部非法碎片并去悬挂逗号 →
用括号栈（跳过字符串内容）精确补齐缺失的 `]` / `}`。

## 6. 降级与兜底

- Google 天气查询失败时尝试高德 REST。缺少可靠数据时标注待确认。
- `_create_fallback_plan(request)`：构造一个"占位行程"（每天 2 个假景点 + 三餐），当前**未在主流程使用**，
  仅供极端情况手工调用。

## 7. 复刻清单

- [ ] 小红书搜索景点，地图服务查询天气和酒店，规划智能体汇总。
- [ ] 规划阶段 `temperature=0.2`、独立超时、超时重试一次。
- [ ] JSON 修复 6 步流水线 + LLM 修复兜底。
- [ ] 规划结果后置补全（`cities`、单城市 `day.city`）。
- [ ] 逐城市进度回调，兼容同步/异步回调函数。
