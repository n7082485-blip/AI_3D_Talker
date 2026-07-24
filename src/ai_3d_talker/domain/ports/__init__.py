"""Technology-independent interfaces implemented by infrastructure adapters."""

from ai_3d_talker.domain.ports.conversation_repository import ConversationRepository
from ai_3d_talker.domain.ports.llm_provider import LLMProvider

__all__ = ["ConversationRepository", "LLMProvider"]
