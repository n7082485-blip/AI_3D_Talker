"""Immutable conversation aggregate."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from uuid import uuid4

from ai_3d_talker.domain.entities.chat import ChatMessage


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _conversation_id() -> str:
    return str(uuid4())


@dataclass(frozen=True, slots=True)
class Conversation:
    """A versionable conversation and its ordered messages."""

    id: str = field(default_factory=_conversation_id)
    title: str = "新对话"
    messages: tuple[ChatMessage, ...] = ()
    created_at: datetime = field(default_factory=_utc_now)
    updated_at: datetime = field(default_factory=_utc_now)

    def append(self, message: ChatMessage) -> Conversation:
        """Return a new aggregate with one message appended."""
        return replace(self, messages=(*self.messages, message), updated_at=_utc_now())

    def rename(self, title: str) -> Conversation:
        """Return a renamed aggregate."""
        normalized = title.strip()
        if not normalized:
            raise ValueError("Conversation title cannot be empty.")
        return replace(self, title=normalized, updated_at=_utc_now())
