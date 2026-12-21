"""LLM服务模块"""

import os
import re

import httpx
from openai import BadRequestError, OpenAI
from ..config import get_settings

# 全局LLM实例
_llm_instance = None

# 采样参数（temperature / top_p）。部分新模型只接受默认值，传入其它值会直接 400：
#   - Claude 4.7 及以后（含 OpenAI 兼容接口）：temperature < 1 或 top_p != 0.99 均报错
#   - OpenAI gpt-5 / gpt-5-mini / gpt-5-nano 及 o 系列推理模型：只接受默认 temperature
# 已知模型直接不发送；其它模型（中转/别名/新模型）遇到 400 时去掉采样参数重试一次，
# 重试成功才记住该模型（错误文案各家不同，不依赖文案判断）。
_SAMPLING_KEYS = ("temperature", "top_p")
_FIXED_SAMPLING_MODEL = re.compile(
    r"claude-(opus-4-[7-9]|opus-[5-9]|sonnet-[5-9]|haiku-[5-9]|fable|mythos)"
    r"|(^|/)gpt-5(-mini|-nano)?(-\d{4}-\d{2}-\d{2})?$|(^|/)o[134](-mini|-pro)?$"
)
_models_without_sampling: set = set()


def model_rejects_sampling(model: str) -> bool:
    return model in _models_without_sampling or bool(_FIXED_SAMPLING_MODEL.search(model or ""))


def remember_model_rejects_sampling(model: str) -> None:
    if model not in _models_without_sampling:
        _models_without_sampling.add(model)
        print(f"⚠️  模型 {model} 不接受自定义 temperature/top_p，已改为使用模型默认采样参数")


def has_sampling(payload: dict) -> bool:
    return any(payload.get(k) is not None for k in _SAMPLING_KEYS)


def strip_sampling(payload: dict) -> dict:
    return {k: v for k, v in payload.items() if k not in _SAMPLING_KEYS}


async def post_chat_completion(client: httpx.AsyncClient, url: str, payload: dict, headers: dict) -> httpx.Response:
    """直接用 httpx 调用 /chat/completions 的地方共用：模型拒绝采样参数时去掉后重试一次。"""
    model = payload.get("model", "")
    if model_rejects_sampling(model):
        payload = strip_sampling(payload)
    response = await client.post(url, json=payload, headers=headers)
    if response.status_code == 400 and has_sampling(payload):
        retry = await client.post(url, json=strip_sampling(payload), headers=headers)
        if retry.is_success:
            remember_model_rejects_sampling(model)
            return retry
    return response


def _clear_system_proxy_env() -> None:
    """清理系统级代理环境变量，避免 LLM / 其他非 Google 服务误继承代理配置。"""
    for key in (
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
    ):
        os.environ.pop(key, None)


class DirectOpenAILLM:
    """轻量 LLM 适配器，避免 HelloAgentsLLM 构造阶段自动继承系统代理。"""

    def __init__(self, model: str, api_key: str, base_url: str, timeout: int):
        self.provider = "openai-compatible"
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
            http_client=httpx.Client(
                timeout=self.timeout,
                trust_env=False,
            ),
            default_headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )

    def invoke(self, messages, **kwargs):
        """兼容 HelloAgentsLLM 的核心接口，默认使用流式输出并拼接为纯文本。"""
        stream = kwargs.pop("stream", True)
        # 允许调用方为单次请求覆盖超时（行程规划阶段会传入
        # TRIP_PLANNER_TIMEOUT，需要比 LLM_TIMEOUT 更长）。未提供时沿用
        # 客户端级的 LLM_TIMEOUT，因此不改变既有调用方的行为。
        request_timeout = kwargs.pop("timeout", None)
        client = (
            self._client.with_options(timeout=request_timeout)
            if request_timeout is not None
            else self._client
        )
        request_kwargs = {
            "model": kwargs.get("model", self.model),
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens"),
            "top_p": kwargs.get("top_p"),
            "stop": kwargs.get("stop"),
        }

        if kwargs.get("response_format") is not None:
            request_kwargs["response_format"] = kwargs["response_format"]

        if kwargs.get("tools") is not None:
            request_kwargs["tools"] = kwargs["tools"]
        if kwargs.get("tool_choice") is not None:
            request_kwargs["tool_choice"] = kwargs["tool_choice"]

        if model_rejects_sampling(request_kwargs["model"]):
            request_kwargs = strip_sampling(request_kwargs)

        try:
            return self._create(client, request_kwargs, stream)
        except BadRequestError as exc:
            if not has_sampling(request_kwargs):
                raise
            try:
                result = self._create(client, strip_sampling(request_kwargs), stream)
            except Exception:
                raise exc
            remember_model_rejects_sampling(request_kwargs["model"])
            return result

    @staticmethod
    def _create(client, request_kwargs, stream):
        if stream:
            request_kwargs = {**request_kwargs, "stream": True}
            stream_resp = client.chat.completions.create(**request_kwargs)
            content_parts = []
            for chunk in stream_resp:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                piece = getattr(delta, "content", None)
                if piece:
                    content_parts.append(piece)
            return "".join(content_parts)

        response = client.chat.completions.create(**request_kwargs)
        choice = response.choices[0]
        content = getattr(choice.message, "content", None) or ""
        return content

    def __call__(self, messages, **kwargs):
        return self.invoke(messages, **kwargs)


def get_llm() -> DirectOpenAILLM:
    """
    获取LLM实例(单例模式)
    
    Returns:
        HelloAgentsLLM实例
    """
    global _llm_instance
    
    if _llm_instance is None:
        settings = get_settings()
        _clear_system_proxy_env()

        api_key = (
            settings.openai_api_key
            or os.getenv("LLM_API_KEY")
            or os.getenv("OPENAI_API_KEY")
            or ""
        )
        base_url = (
            settings.openai_base_url
            or os.getenv("LLM_BASE_URL")
            or os.getenv("OPENAI_BASE_URL")
            or "https://api.openai.com/v1"
        )
        model = (
            settings.openai_model
            or os.getenv("LLM_MODEL_ID")
            or os.getenv("OPENAI_MODEL")
            or "gpt-4"
        )
        timeout = int(os.getenv("LLM_TIMEOUT", "60"))

        _llm_instance = DirectOpenAILLM(
            model=model,
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )
        
        print(f"✅ LLM服务初始化成功")
        print(f"   提供商: {_llm_instance.provider}")
        print(f"   模型: {_llm_instance.model}")
    
    return _llm_instance


def reset_llm():
    """重置LLM实例(用于测试或重新配置)"""
    global _llm_instance
    _llm_instance = None
    _models_without_sampling.clear()

