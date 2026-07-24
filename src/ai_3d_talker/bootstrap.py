"""Shared dependency composition for desktop and service entry points."""

from __future__ import annotations

from ai_3d_talker.application import AgentFacade, ConversationService
from ai_3d_talker.infrastructure.config import AppSettings, load_settings
from ai_3d_talker.infrastructure.llm import build_llm_provider
from ai_3d_talker.infrastructure.logging import configure_logging
from ai_3d_talker.infrastructure.persistence import SQLiteConversationRepository


def build_agent(settings: AppSettings | None = None) -> AgentFacade:
    """Build a fully wired in-process AgentFacade."""
    active_settings = settings or load_settings()
    secret = (
        active_settings.deepseek_api_key.get_secret_value()
        if active_settings.deepseek_api_key is not None
        else ""
    )
    configure_logging(
        data_dir=active_settings.resolved_data_dir,
        level=active_settings.log_level,
        secrets=[secret],
    )
    provider = build_llm_provider(active_settings)
    database_path = active_settings.resolved_data_dir / "conversations.db"
    repository = SQLiteConversationRepository(database_path)
    conversations = ConversationService(repository)
    return AgentFacade(provider, conversations)
