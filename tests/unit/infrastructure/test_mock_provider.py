from ai_3d_talker.domain.entities import ChatMessage, ChatRequest, MessageRole
from ai_3d_talker.infrastructure.llm import MockLLMProvider


def test_mock_provider_complete_and_stream_match() -> None:
    provider = MockLLMProvider(chunk_size=3)
    request = ChatRequest([ChatMessage(MessageRole.USER, "你好")], request_id="request-1")

    response = provider.complete(request)
    chunks = list(provider.stream(request))

    assert response.provider == "mock"
    assert response.request_id == "request-1"
    assert "你好" in response.content
    assert "".join(chunk.content for chunk in chunks) == response.content
    assert chunks[-1].is_final is True
    assert provider.healthcheck() is True
