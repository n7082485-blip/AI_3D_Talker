import json
from pathlib import Path

from ai_3d_talker.infrastructure.config import EditableSettings, UserSettingsStore


def test_user_settings_store_keeps_secret_out_of_json(tmp_path: Path) -> None:
    secrets: dict[tuple[str, str], str] = {}

    def read_secret(service: str, name: str) -> str | None:
        return secrets.get((service, name))

    def write_secret(service: str, name: str, value: str) -> None:
        secrets[(service, name)] = value

    store = UserSettingsStore(
        tmp_path,
        secret_reader=read_secret,
        secret_writer=write_secret,
    )
    settings = EditableSettings(
        llm_provider="deepseek",
        deepseek_base_url="https://api.deepseek.com",
        deepseek_model="configured-model",
        deepseek_timeout_seconds=60,
        deepseek_max_retries=2,
    )

    store.save(settings, api_key="test-secret")

    raw_file = store.path.read_text(encoding="utf-8")
    payload = json.loads(raw_file)
    assert "test-secret" not in raw_file
    assert payload["settings"]["llm_provider"] == "deepseek"
    assert store.load_values()["deepseek_model"] == "configured-model"
    assert store.load_deepseek_api_key() == "test-secret"
