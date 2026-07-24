"""Public API schemas kept separate from domain entities."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from ai_3d_talker.application import AgentReply, ConversationSummary
from ai_3d_talker.domain.entities import Conversation


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class HealthResponse(StrictSchema):
    status: str
    provider: str
    provider_ready: bool
    version: str


class CreateConversationInput(StrictSchema):
    title: str = Field(default="新对话", max_length=100)


class ChatInput(StrictSchema):
    message: str = Field(min_length=1, max_length=20_000)
    conversation_id: str | None = None


class MessageView(StrictSchema):
    role: str
    content: str
    created_at: datetime


class ConversationView(StrictSchema):
    id: str
    title: str
    messages: list[MessageView]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, conversation: Conversation) -> ConversationView:
        return cls(
            id=conversation.id,
            title=conversation.title,
            messages=[
                MessageView(
                    role=message.role.value,
                    content=message.content,
                    created_at=message.created_at,
                )
                for message in conversation.messages
            ],
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
        )


class ConversationSummaryView(StrictSchema):
    id: str
    title: str
    message_count: int
    updated_at: datetime

    @classmethod
    def from_application(cls, summary: ConversationSummary) -> ConversationSummaryView:
        return cls(
            id=summary.id,
            title=summary.title,
            message_count=summary.message_count,
            updated_at=summary.updated_at,
        )


class ChatOutput(StrictSchema):
    conversation_id: str
    content: str
    provider: str
    model: str
    request_id: str
    finish_reason: str | None

    @classmethod
    def from_application(cls, reply: AgentReply) -> ChatOutput:
        return cls(
            conversation_id=reply.conversation_id,
            content=reply.response.content,
            provider=reply.response.provider,
            model=reply.response.model,
            request_id=reply.response.request_id,
            finish_reason=reply.response.finish_reason,
        )


class DeleteResponse(StrictSchema):
    deleted: bool


class ErrorResponse(StrictSchema):
    code: str
    message: str
