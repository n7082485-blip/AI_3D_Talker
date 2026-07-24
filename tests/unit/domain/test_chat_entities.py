import pytest

from ai_3d_talker.domain.entities import ChatMessage, ChatRequest, MessageRole


def test_chat_message_normalizes_content_and_freezes_metadata() -> None:
    message = ChatMessage(MessageRole.USER, "  hello  ", metadata={"source": "test"})

    assert message.content == "hello"
    assert message.metadata["source"] == "test"
    with pytest.raises(TypeError):
        message.metadata["source"] = "changed"  # type: ignore[index]


def test_chat_request_rejects_invalid_values() -> None:
    message = ChatMessage(MessageRole.USER, "hello")

    with pytest.raises(ValueError, match="Temperature"):
        ChatRequest([message], temperature=3)
    with pytest.raises(ValueError, match="max_tokens"):
        ChatRequest([message], max_tokens=0)
