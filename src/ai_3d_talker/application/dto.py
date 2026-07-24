"""Stable application-layer return types."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ai_3d_talker.domain.entities import ChatResponse


@dataclass(frozen=True, slots=True)
class ConversationSummary:
    id: str
    title: str
    message_count: int
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class AgentReply:
    conversation_id: str
    response: ChatResponse
