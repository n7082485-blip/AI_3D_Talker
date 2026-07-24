"""Technology-independent chat data structures."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from types import MappingProxyType
from uuid import uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _request_id() -> str:
    return str(uuid4())


class MessageRole(str, Enum):
    """Supported roles in an LLM conversation."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass(frozen=True, slots=True)
class ChatMessage:
    """One immutable conversation message."""

    role: MessageRole
    content: str
    created_at: datetime = field(default_factory=_utc_now)
    metadata: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        normalized = self.content.strip()
        if not normalized:
            raise ValueError("Chat message content cannot be empty.")
        object.__setattr__(self, "content", normalized)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ChatRequest:
    """A provider-neutral completion request."""

    messages: Sequence[ChatMessage]
    request_id: str = field(default_factory=_request_id)
    model: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None

    def __post_init__(self) -> None:
        if not self.messages:
            raise ValueError("A chat request requires at least one message.")
        if self.temperature is not None and not 0 <= self.temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")
        if self.max_tokens is not None and self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive.")
        object.__setattr__(self, "messages", tuple(self.messages))


@dataclass(frozen=True, slots=True)
class TokenUsage:
    """Provider-reported token counts when available."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass(frozen=True, slots=True)
class ChatResponse:
    """A completed provider response."""

    content: str
    request_id: str
    provider: str
    model: str
    finish_reason: str | None = None
    usage: TokenUsage | None = None

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("Chat response content cannot be empty.")


@dataclass(frozen=True, slots=True)
class ChatChunk:
    """One incremental piece of a streaming response."""

    content: str
    request_id: str
    provider: str
    model: str
    is_final: bool = False
    finish_reason: str | None = None


@dataclass(frozen=True, slots=True)
class ProviderCapabilities:
    """Features exposed by a concrete LLM provider."""

    streaming: bool
    tool_calling: bool = False
    vision: bool = False
