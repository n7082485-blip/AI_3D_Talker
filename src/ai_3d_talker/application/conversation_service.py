"""Conversation lifecycle and context management."""

from __future__ import annotations

from ai_3d_talker.application.dto import ConversationSummary
from ai_3d_talker.domain.entities import ChatMessage, Conversation, MessageRole
from ai_3d_talker.domain.errors import ConversationNotFoundError
from ai_3d_talker.domain.ports import ConversationRepository


class ConversationService:
    """Manage conversation aggregates independently of storage technology."""

    def __init__(self, repository: ConversationRepository) -> None:
        self._repository = repository

    def create(self, title: str = "新对话") -> Conversation:
        conversation = Conversation(title=title.strip() or "新对话")
        self._repository.save(conversation)
        return conversation

    def get(self, conversation_id: str) -> Conversation:
        conversation = self._repository.get(conversation_id)
        if conversation is None:
            raise ConversationNotFoundError(f"Conversation not found: {conversation_id}")
        return conversation

    def add_message(
        self,
        conversation_id: str,
        role: MessageRole,
        content: str,
    ) -> Conversation:
        conversation = self.get(conversation_id)
        updated = conversation.append(ChatMessage(role=role, content=content))
        should_generate_title = (
            role is MessageRole.USER
            and not conversation.messages
            and conversation.title == "新对话"
        )
        if should_generate_title:
            title = content.strip().replace("\n", " ")[:30]
            updated = updated.rename(title or "新对话")
        self._repository.save(updated)
        return updated

    def list_summaries(self) -> tuple[ConversationSummary, ...]:
        return tuple(
            ConversationSummary(
                id=item.id,
                title=item.title,
                message_count=len(item.messages),
                updated_at=item.updated_at,
            )
            for item in self._repository.list_all()
        )

    def delete(self, conversation_id: str) -> bool:
        return self._repository.delete(conversation_id)

    def clear(self) -> None:
        self._repository.clear()
