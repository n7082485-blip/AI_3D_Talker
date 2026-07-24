"""Thread-safe in-memory conversation repository."""

from __future__ import annotations

from threading import RLock

from ai_3d_talker.domain.entities import Conversation
from ai_3d_talker.domain.ports import ConversationRepository


class InMemoryConversationRepository(ConversationRepository):
    """Keep immutable conversation aggregates in process memory."""

    def __init__(self) -> None:
        self._items: dict[str, Conversation] = {}
        self._lock = RLock()

    def save(self, conversation: Conversation) -> None:
        with self._lock:
            self._items[conversation.id] = conversation

    def get(self, conversation_id: str) -> Conversation | None:
        with self._lock:
            return self._items.get(conversation_id)

    def list_all(self) -> tuple[Conversation, ...]:
        with self._lock:
            return tuple(
                sorted(self._items.values(), key=lambda item: item.updated_at, reverse=True)
            )

    def delete(self, conversation_id: str) -> bool:
        with self._lock:
            return self._items.pop(conversation_id, None) is not None

    def clear(self) -> None:
        with self._lock:
            self._items.clear()
