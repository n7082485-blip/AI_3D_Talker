"""Contract for replaceable language-model providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator

from ai_3d_talker.domain.entities import (
    ChatChunk,
    ChatRequest,
    ChatResponse,
    ProviderCapabilities,
)


class LLMProvider(ABC):
    """Provider-neutral synchronous and streaming LLM contract."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the stable provider identifier."""

    @property
    @abstractmethod
    def capabilities(self) -> ProviderCapabilities:
        """Return supported optional features."""

    @abstractmethod
    def complete(self, request: ChatRequest) -> ChatResponse:
        """Return one complete response."""

    @abstractmethod
    def stream(self, request: ChatRequest) -> Iterator[ChatChunk]:
        """Yield incremental response chunks."""

    @abstractmethod
    def healthcheck(self) -> bool:
        """Return whether the provider is locally ready for requests."""

    def close(self) -> None:
        """Release provider resources when needed."""
        return None
