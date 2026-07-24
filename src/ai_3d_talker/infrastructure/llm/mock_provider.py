"""Deterministic offline provider for development, tests, and demonstrations."""

from __future__ import annotations

import time
from collections.abc import Iterator

from ai_3d_talker.domain.entities import (
    ChatChunk,
    ChatRequest,
    ChatResponse,
    MessageRole,
    ProviderCapabilities,
    TokenUsage,
)
from ai_3d_talker.domain.errors import ProviderError
from ai_3d_talker.domain.ports import LLMProvider


class MockLLMProvider(LLMProvider):
    """Return predictable local replies without network or credentials."""

    def __init__(self, *, delay_seconds: float = 0.0, chunk_size: int = 4) -> None:
        if delay_seconds < 0:
            raise ValueError("delay_seconds cannot be negative.")
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")
        self._delay_seconds = delay_seconds
        self._chunk_size = chunk_size

    @property
    def name(self) -> str:
        return "mock"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(streaming=True)

    def _reply_for(self, request: ChatRequest) -> str:
        user_messages = [
            message.content for message in request.messages if message.role is MessageRole.USER
        ]
        if not user_messages:
            raise ProviderError("Mock provider requires at least one user message.")
        return f"Mock AI：我收到了你的消息——{user_messages[-1]}"

    def complete(self, request: ChatRequest) -> ChatResponse:
        if self._delay_seconds:
            time.sleep(self._delay_seconds)
        reply = self._reply_for(request)
        return ChatResponse(
            content=reply,
            request_id=request.request_id,
            provider=self.name,
            model="mock-v1",
            finish_reason="stop",
            usage=TokenUsage(),
        )

    def stream(self, request: ChatRequest) -> Iterator[ChatChunk]:
        reply = self._reply_for(request)
        for offset in range(0, len(reply), self._chunk_size):
            if self._delay_seconds:
                time.sleep(self._delay_seconds)
            yield ChatChunk(
                content=reply[offset : offset + self._chunk_size],
                request_id=request.request_id,
                provider=self.name,
                model="mock-v1",
            )
        yield ChatChunk(
            content="",
            request_id=request.request_id,
            provider=self.name,
            model="mock-v1",
            is_final=True,
            finish_reason="stop",
        )

    def healthcheck(self) -> bool:
        return True
