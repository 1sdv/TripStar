"""回归测试：模型拒绝 temperature/top_p 时自动去掉采样参数重试。

Claude 4.7 及以后（含 OpenAI 兼容接口）与 OpenAI gpt-5/-mini/-nano、o 系列只接受默认采样参数，
传入 temperature=0.7 等会直接 400，导致行程规划与行程问答全部失败。
完全离线：用 httpx.MockTransport 模拟服务端。
"""

import asyncio
import json
import sys
import unittest
from pathlib import Path

import httpx
from openai import OpenAI

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services import llm_service
from app.services.llm_service import DirectOpenAILLM, post_chat_completion

NEUTRAL = "This model does not support the sampling settings in this request."
REJECT = "Unsupported value: 'temperature' does not support 0.7 with this model. Only the default (1) value is supported."


def _server(strict_models, seen):
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append(body)
        if body["model"] in strict_models and body.get("temperature") not in (None, 1):
            msg = NEUTRAL if body["model"].startswith("relay-") else REJECT
            return httpx.Response(400, json={"error": {"message": msg, "type": "invalid_request_error"}})
        if body["model"] == "broken":
            return httpx.Response(400, json={"error": {"message": "messages: field required", "type": "invalid_request_error"}})
        return httpx.Response(200, json={"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
                                         "choices": [{"index": 0, "finish_reason": "stop",
                                                      "message": {"role": "assistant", "content": "ok"}}]})
    return handler


def _llm(model, seen, strict):
    llm = DirectOpenAILLM(model=model, api_key="k", base_url="https://llm.test/v1", timeout=5)
    llm._client = OpenAI(api_key="k", base_url="https://llm.test/v1", max_retries=0,
                         http_client=httpx.Client(transport=httpx.MockTransport(_server(strict, seen))))
    return llm


class SamplingFallbackTest(unittest.TestCase):
    def setUp(self):
        llm_service._models_without_sampling.clear()

    def test_known_strict_model_never_gets_sampling(self):
        seen = []
        llm = _llm("claude-sonnet-5-5", seen, {"claude-sonnet-5-5"})
        self.assertEqual(llm.invoke([{"role": "user", "content": "hi"}], temperature=0.2, stream=False), "ok")
        self.assertEqual(len(seen), 1)
        self.assertNotIn("temperature", seen[0])
        self.assertNotIn("top_p", seen[0])

    def test_unknown_strict_model_retries_once_then_omits(self):
        # 中转/别名模型名不在已知列表里，且错误文案不提 temperature
        seen = []
        llm = _llm("relay-sonnet", seen, {"relay-sonnet"})
        self.assertEqual(llm.invoke([{"role": "user", "content": "hi"}], temperature=0.2, stream=False), "ok")
        self.assertEqual([("temperature" in b) for b in seen], [True, False])
        llm.invoke([{"role": "user", "content": "hi"}], stream=False)
        self.assertEqual(len(seen), 3)
        self.assertNotIn("temperature", seen[2])

    def test_model_that_accepts_temperature_is_unchanged(self):
        seen = []
        llm = _llm("deepseek-chat", seen, set())
        llm.invoke([{"role": "user", "content": "hi"}], temperature=0.2, stream=False)
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0]["temperature"], 0.2)

    def test_other_400_raises_original_and_is_not_remembered(self):
        seen = []
        llm = _llm("broken", seen, set())
        with self.assertRaises(Exception) as ctx:
            llm.invoke([{"role": "user", "content": "hi"}], stream=False)
        self.assertIn("messages: field required", str(ctx.exception))
        self.assertFalse(llm_service.model_rejects_sampling("broken"))

    def test_httpx_call_sites(self):
        seen = []

        async def go():
            async with httpx.AsyncClient(transport=httpx.MockTransport(_server({"relay-x"}, seen))) as c:
                r = await post_chat_completion(c, "https://llm.test/v1/chat/completions",
                                               {"model": "relay-x", "messages": [], "temperature": 0.7, "max_tokens": 10}, {})
                return r.status_code
        self.assertEqual(asyncio.run(go()), 200)
        self.assertEqual([("temperature" in b) for b in seen], [True, False])
        self.assertEqual(seen[1]["max_tokens"], 10)
        self.assertTrue(llm_service.model_rejects_sampling("relay-x"))

    def test_reset_llm_forgets(self):
        llm_service.remember_model_rejects_sampling("relay-y")
        llm_service.reset_llm()
        self.assertFalse(llm_service.model_rejects_sampling("relay-y"))


if __name__ == "__main__":
    unittest.main()
