"""Environment-backed settings with explicit secret handling."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from platformdirs import user_data_path
from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from ai_3d_talker.domain.errors import ConfigurationError
from ai_3d_talker.infrastructure.config.user_store import UserSettingsStore


class AppSettings(BaseSettings):
    """Validated settings shared by desktop and API composition roots."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    environment: Literal["development", "test", "production"] = Field(
        default="development", validation_alias="AI3D_ENV"
    )
    log_level: str = Field(default="INFO", validation_alias="AI3D_LOG_LEVEL")
    llm_provider: str = Field(default="mock", validation_alias="AI3D_LLM_PROVIDER")
    data_dir: Path | None = Field(default=None, validation_alias="AI3D_DATA_DIR")
    api_host: str = Field(default="127.0.0.1", validation_alias="AI3D_API_HOST")
    api_port: int = Field(default=8000, ge=1, le=65_535, validation_alias="AI3D_API_PORT")
    cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        validation_alias="AI3D_CORS_ORIGINS",
    )

    deepseek_api_key: SecretStr | None = Field(default=None, validation_alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field(
        default="https://api.deepseek.com", validation_alias="DEEPSEEK_BASE_URL"
    )
    deepseek_model: str | None = Field(default=None, validation_alias="DEEPSEEK_MODEL")
    deepseek_timeout_seconds: float = Field(
        default=60.0, gt=0, validation_alias="DEEPSEEK_TIMEOUT_SECONDS"
    )
    deepseek_max_retries: int = Field(
        default=2, ge=0, le=10, validation_alias="DEEPSEEK_MAX_RETRIES"
    )

    @property
    def resolved_data_dir(self) -> Path:
        """Return the explicit or platform-standard application data directory."""
        if self.data_dir is not None:
            return self.data_dir.expanduser().resolve()
        return user_data_path("AI_3D_Talker", "AI_3D_Talker", ensure_exists=False)

    @property
    def resolved_cors_origins(self) -> list[str]:
        """Return normalized browser origins without accepting wildcard credentials."""
        return [
            origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()
        ]

    def validate_selected_provider(self) -> None:
        """Validate only settings required by the selected provider."""
        provider = self.llm_provider.strip().lower()
        if provider not in {"mock", "deepseek"}:
            raise ConfigurationError(f"Unsupported LLM provider: {provider}")
        if provider != "deepseek":
            return
        key = self.deepseek_api_key.get_secret_value().strip() if self.deepseek_api_key else ""
        if not key:
            raise ConfigurationError(
                "DEEPSEEK_API_KEY is required for the DeepSeek provider.",
                user_message="尚未配置 DeepSeek API Key，可切换到 Mock 模式继续使用。",
            )
        if not self.deepseek_model or not self.deepseek_model.strip():
            raise ConfigurationError(
                "DEEPSEEK_MODEL is required for the DeepSeek provider.",
                user_message="尚未配置 DeepSeek 模型名称，请参考官方文档填写。",
            )


def load_settings(env_file: str | Path = ".env") -> AppSettings:
    """Load settings from process environment and an optional local env file."""
    try:
        # BaseSettings accepts this documented runtime option, but its dataclass transform
        # does not expose the private constructor parameter to mypy.
        environment_settings = AppSettings(_env_file=env_file)  # type: ignore[call-arg]
        store = UserSettingsStore(environment_settings.resolved_data_dir)
        user_values = store.load_values()
        merged = environment_settings.model_dump()
        for field_name, value in user_values.items():
            if field_name not in environment_settings.model_fields_set:
                merged[field_name] = value

        selected_provider = str(merged.get("llm_provider", "mock")).strip().lower()
        if (
            selected_provider == "deepseek"
            and "deepseek_api_key" not in environment_settings.model_fields_set
        ):
            stored_key = store.load_deepseek_api_key()
            if stored_key:
                merged["deepseek_api_key"] = SecretStr(stored_key)
        return AppSettings.model_validate(merged)
    except ValidationError as error:
        raise ConfigurationError(
            f"Invalid application configuration: {error}",
            user_message="配置文件格式或数值无效，请检查 .env 后重试。",
        ) from error
