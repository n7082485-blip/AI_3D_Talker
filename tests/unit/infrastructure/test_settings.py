from pathlib import Path

import pytest

from ai_3d_talker.domain.errors import ConfigurationError
from ai_3d_talker.infrastructure.config import load_settings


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
