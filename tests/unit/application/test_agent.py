from ai_3d_talker.application import AgentFacade, ConversationService
from ai_3d_talker.domain.entities import MessageRole
from ai_3d_talker.infrastructure.llm import MockLLMProvider
from ai_3d_talker.infrastructure.persistence import InMemoryConversationRepository


def build_test_agent() -> AgentFacade:
    service = ConversationService(InMemoryConversationRepository())
    return AgentFacade(MockLLMProvider(chunk_size=2), service)


def test_agent_chat_persists_context() -> None:
    agent = build_test_agent()

    first = agent.chat("第一条")
    second = agent.chat("第二条", first.conversation_id)
    conversation = agent.get_conversation(first.conversation_id)

    assert second.conversation_id == first.conversation_id
    assert [message.role for message in conversation.messages] == [
        MessageRole.USER,
        MessageRole.ASSISTANT,
        MessageRole.USER,
        MessageRole.ASSISTANT,
    ]
    assert conversation.title == "第一条"


def test_agent_stream_persists_complete_assistant_reply() -> None:
    agent = build_test_agent()
    conversation = agent.create_conversation()

    chunks = list(agent.stream_chat("流式消息", conversation.id))
    saved = agent.get_conversation(conversation.id)

    assert chunks[-1].is_final is True
    assert saved.messages[-1].role is MessageRole.ASSISTANT
    assert saved.messages[-1].content == "".join(chunk.content for chunk in chunks)


def test_agent_can_clear_all_conversations() -> None:
    agent = build_test_agent()
    agent.create_conversation("A")
    agent.create_conversation("B")

    agent.clear_conversations()

    assert agent.list_conversations() == ()
