"""Persistence contract for conversations."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ai_3d_talker.domain.entities import Conversation


class ConversationRepository(ABC):
    """Storage-neutral conversation repository."""

    @abstractmethod
    def save(self, conversation: Conversation) -> None:
        """Create or replace one conversation."""

    @abstractmethod
    def get(self, conversation_id: str) -> Conversation | None:
        """Return one conversation or ``None``."""

    @abstractmethod
    def list_all(self) -> tuple[Conversation, ...]:
        """Return all conversations ordered by most recent update."""

    @abstractmethod
    def delete(self, conversation_id: str) -> bool:
        """Delete one conversation and report whether it existed."""

    @abstractmethod
    def clear(self) -> None:
        """Delete all conversations."""
