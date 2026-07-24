from ai_3d_talker.domain.entities import Conversation
from ai_3d_talker.infrastructure.persistence import InMemoryConversationRepository


def test_memory_repository_crud() -> None:
    repository = InMemoryConversationRepository()
    conversation = Conversation(title="Test")

    repository.save(conversation)

    assert repository.get(conversation.id) == conversation
    assert repository.list_all() == (conversation,)
    assert repository.delete(conversation.id) is True
    assert repository.delete(conversation.id) is False
