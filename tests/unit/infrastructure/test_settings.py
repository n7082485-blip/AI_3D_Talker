from pathlib import Path

import pytest

from ai_3d_talker.domain.errors import ConfigurationError
from ai_3d_talker.infrastructure.config import (
    EditableSettings,
    UserSettingsStore,
    load_settings,
)


def test_default_settings_use_mock_and_custom_data_dir(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("AI3D_DATA_DIR", str(tmp_path))
    settings = load_settings(tmp_path / "missing.env")

    assert settings.llm_provider == "mock"
    assert settings.resolved_data_dir == tmp_path.resolve()
    settings.validate_selected_provider()


def test_deepseek_requires_secret_and_model(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("AI3D_LLM_PROVIDER", "deepseek")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)

    settings = load_settings(tmp_path / "missing.env")

    with pytest.raises(ConfigurationError, match="DEEPSEEK_API_KEY"):
        settings.validate_selected_provider()


def test_invalid_environment_value_becomes_project_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("DEEPSEEK_TIMEOUT_SECONDS", "not-a-number")

    with pytest.raises(ConfigurationError, match="Invalid application configuration"):
        load_settings(tmp_path / "missing.env")


def test_user_settings_and_stored_secret_are_loaded(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("AI3D_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("AI3D_LLM_PROVIDER", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    store = UserSettingsStore(
        tmp_path,
        secret_reader=lambda _service, _name: "stored-key",
        secret_writer=lambda _service, _name, _value: None,
    )
    store.save(
        EditableSettings(
            llm_provider="deepseek",
            deepseek_base_url="https://api.deepseek.com",
            deepseek_model="stored-model",
            deepseek_timeout_seconds=45,
            deepseek_max_retries=1,
        )
    )
    monkeypatch.setattr(UserSettingsStore, "load_deepseek_api_key", lambda _self: "stored-key")

    settings = load_settings(tmp_path / "missing.env")

    assert settings.llm_provider == "deepseek"
    assert settings.deepseek_model == "stored-model"
    assert settings.deepseek_api_key is not None
    assert settings.deepseek_api_key.get_secret_value() == "stored-key"
