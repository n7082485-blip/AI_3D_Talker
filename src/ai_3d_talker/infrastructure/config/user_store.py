"""User-editable non-secret settings plus OS credential storage."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import keyring

from ai_3d_talker.domain.errors import ConfigurationError

SecretReader = Callable[[str, str], str | None]
SecretWriter = Callable[[str, str, str], None]


@dataclass(frozen=True, slots=True)
class EditableSettings:
    llm_provider: str
    deepseek_base_url: str
    deepseek_model: str
    deepseek_timeout_seconds: float
    deepseek_max_retries: int


class UserSettingsStore:
    """Persist safe settings as JSON and API keys in the operating-system keyring."""

    SCHEMA_VERSION = 1
    KEYRING_SERVICE = "AI_3D_Talker"
    DEEPSEEK_KEY_NAME = "deepseek_api_key"

    def __init__(
        self,
        data_dir: Path,
        *,
        secret_reader: SecretReader = keyring.get_password,
        secret_writer: SecretWriter = keyring.set_password,
    ) -> None:
        self._path = data_dir / "settings.json"
        self._secret_reader = secret_reader
        self._secret_writer = secret_writer

    @property
    def path(self) -> Path:
        return self._path

    def load_values(self) -> dict[str, object]:
        if not self._path.exists():
            return {}
        try:
            payload = cast(dict[str, object], json.loads(self._path.read_text(encoding="utf-8")))
            if payload.get("schema_version") != self.SCHEMA_VERSION:
                raise ConfigurationError("Unsupported user settings schema version.")
            raw_settings = payload.get("settings", {})
            if not isinstance(raw_settings, Mapping):
                raise ConfigurationError("User settings payload is not an object.")
            allowed = {
                "llm_provider",
                "deepseek_base_url",
                "deepseek_model",
                "deepseek_timeout_seconds",
                "deepseek_max_retries",
            }
            return {str(key): value for key, value in raw_settings.items() if key in allowed}
        except ConfigurationError:
            raise
        except (OSError, json.JSONDecodeError, TypeError) as error:
            raise ConfigurationError(
                f"Failed to read user settings: {error}",
                user_message="用户设置文件损坏或无法读取，请检查应用数据目录。",
            ) from error

    def load_deepseek_api_key(self) -> str | None:
        try:
            return self._secret_reader(self.KEYRING_SERVICE, self.DEEPSEEK_KEY_NAME)
        except Exception as error:
            raise ConfigurationError(
                f"Failed to read API key from OS credential store: {error}",
                user_message="无法读取系统凭据库中的 DeepSeek API Key。",
            ) from error

    def save(self, settings: EditableSettings, *, api_key: str | None = None) -> None:
        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "settings": {
                "llm_provider": settings.llm_provider,
                "deepseek_base_url": settings.deepseek_base_url,
                "deepseek_model": settings.deepseek_model,
                "deepseek_timeout_seconds": settings.deepseek_timeout_seconds,
                "deepseek_max_retries": settings.deepseek_max_retries,
            },
        }
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = self._path.with_suffix(".json.tmp")
            temporary_path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            temporary_path.replace(self._path)
            if api_key is not None and api_key.strip():
                self._secret_writer(
                    self.KEYRING_SERVICE,
                    self.DEEPSEEK_KEY_NAME,
                    api_key.strip(),
                )
        except Exception as error:
            raise ConfigurationError(
                f"Failed to save user settings: {error}",
                user_message="无法保存设置或写入系统凭据库。",
            ) from error
