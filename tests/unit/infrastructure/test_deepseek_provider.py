from typing import cast
from unittest.mock import Mock

from openai import OpenAI
from openai.types.chat import ChatCompletion

from ai_3d_talker.domain.entities import ChatMessage, ChatRequest, MessageRole
from ai_3d_talker.infrastructure.llm import DeepSeekProvider


def test_deepseek_provider_maps_sdk_response_without_network() -> None:
    completion = ChatCompletion.model_validate(
        {
            "id": "completion-1",
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {"role": "assistant", "content": "离线响应"},
                }
            ],
            "created": 0,
            "model": "configured-model",
            "object": "chat.completion",
            "usage": {
                "prompt_tokens": 2,
                "completion_tokens": 3,
                "total_tokens": 5,
            },
        }
    )
    fake_client = Mock()
    fake_client.chat.completions.create.return_value = completion
    provider = DeepSeekProvider(
        api_key="test-key",
        base_url="https://example.invalid",
        model="configured-model",
        timeout_seconds=1,
        max_retries=0,
        client=cast(OpenAI, fake_client),
    )
    request = ChatRequest([ChatMessage(MessageRole.USER, "你好")], request_id="request-1")

    response = provider.complete(request)

    assert response.content == "离线响应"
    assert response.usage is not None
    assert response.usage.total_tokens == 5
    assert fake_client.chat.completions.create.call_args.kwargs["model"] == "configured-model"
    assert fake_client.chat.completions.create.call_args.kwargs["stream"] is False
