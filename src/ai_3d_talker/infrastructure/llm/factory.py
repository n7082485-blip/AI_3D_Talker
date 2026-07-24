"""Construct the configured LLM adapter at the composition boundary."""

from ai_3d_talker.domain.errors import ConfigurationError
from ai_3d_talker.domain.ports import LLMProvider
from ai_3d_talker.infrastructure.config import AppSettings
from ai_3d_talker.infrastructure.llm.deepseek_provider import DeepSeekProvider
from ai_3d_talker.infrastructure.llm.mock_provider import MockLLMProvider


def build_llm_provider(settings: AppSettings) -> LLMProvider:
    """Build a provider only after validating its selected configuration."""
    settings.validate_selected_provider()
    provider = settings.llm_provider.strip().lower()
    if provider == "mock":
        return MockLLMProvider(delay_seconds=0.03, chunk_size=3)
    if provider == "deepseek":
        if settings.deepseek_api_key is None or settings.deepseek_model is None:
            raise ConfigurationError("Validated DeepSeek settings are unexpectedly incomplete.")
        return DeepSeekProvider(
            api_key=settings.deepseek_api_key.get_secret_value(),
            base_url=settings.deepseek_base_url,
            model=settings.deepseek_model,
            timeout_seconds=settings.deepseek_timeout_seconds,
            max_retries=settings.deepseek_max_retries,
        )
    raise ConfigurationError(f"Unsupported LLM provider: {provider}")
