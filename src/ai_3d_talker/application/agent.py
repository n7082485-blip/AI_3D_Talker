"""Stable facade coordinating conversations and replaceable model providers."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from threading import Lock, RLock

from ai_3d_talker.application.conversation_service import ConversationService
from ai_3d_talker.application.dto import AgentReply, ConversationSummary
from ai_3d_talker.domain.entities import ChatChunk, ChatRequest, Conversation, MessageRole
from ai_3d_talker.domain.errors import RequestCancelledError
from ai_3d_talker.domain.ports import LLMProvider


class AgentFacade:
    """Application entry point used by desktop, API, and future clients."""

    def __init__(self, provider: LLMProvider, conversations: ConversationService) -> None:
        self._provider = provider
        self._conversations = conversations
        self._locks: dict[str, Lock] = {}
        self._locks_guard = RLock()

    @property
    def provider_name(self) -> str:
        return self._provider.name

    @property
    def provider_ready(self) -> bool:
        return self._provider.healthcheck()

    def create_conversation(self, title: str = "新对话") -> Conversation:
        return self._conversations.create(title)

    def get_conversation(self, conversation_id: str) -> Conversation:
        return self._conversations.get(conversation_id)

    def list_conversations(self) -> tuple[ConversationSummary, ...]:
        return self._conversations.list_summaries()

    def delete_conversation(self, conversation_id: str) -> bool:
        return self._conversations.delete(conversation_id)

    def clear_conversations(self) -> None:
        self._conversations.clear()

    def _conversation_lock(self, conversation_id: str) -> Lock:
        with self._locks_guard:
            return self._locks.setdefault(conversation_id, Lock())

    def chat(self, message: str, conversation_id: str | None = None) -> AgentReply:
        conversation = (
            self.create_conversation()
            if conversation_id is None
            else self.get_conversation(conversation_id)
        )
        with self._conversation_lock(conversation.id):
            updated = self._conversations.add_message(conversation.id, MessageRole.USER, message)
            response = self._provider.complete(ChatRequest(messages=updated.messages))
            self._conversations.add_message(
                conversation.id, MessageRole.ASSISTANT, response.content
            )
        return AgentReply(conversation_id=conversation.id, response=response)

    def stream_chat(
        self,
        message: str,
        conversation_id: str,
        *,
        should_cancel: Callable[[], bool] | None = None,
    ) -> Iterator[ChatChunk]:
        with self._conversation_lock(conversation_id):
            updated = self._conversations.add_message(conversation_id, MessageRole.USER, message)
            request = ChatRequest(messages=updated.messages)
            response_parts: list[str] = []
            for chunk in self._provider.stream(request):
                if should_cancel is not None and should_cancel():
                    raise RequestCancelledError(f"Request cancelled: {request.request_id}")
                if chunk.content:
                    response_parts.append(chunk.content)
                yield chunk
            response = "".join(response_parts).strip()
            if response:
                self._conversations.add_message(conversation_id, MessageRole.ASSISTANT, response)

    def close(self) -> None:
        self._provider.close()
