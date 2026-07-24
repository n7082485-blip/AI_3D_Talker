from pathlib import Path

from PySide6.QtWidgets import QDialog, QDialogButtonBox
from pytestqt.qtbot import QtBot

from ai_3d_talker.infrastructure.config import AppSettings, UserSettingsStore
from ai_3d_talker.presentation.qt import SettingsDialog


def test_settings_dialog_saves_non_secret_configuration(qtbot: QtBot, tmp_path: Path) -> None:
    settings = AppSettings.model_validate({"llm_provider": "mock"})
    store = UserSettingsStore(
        tmp_path,
        secret_reader=lambda _service, _name: None,
        secret_writer=lambda _service, _name, _value: None,
    )
    dialog = SettingsDialog(settings, store)
    qtbot.addWidget(dialog)
    dialog.show()
    button_box = dialog.findChild(QDialogButtonBox)
    assert button_box is not None

    button_box.button(QDialogButtonBox.StandardButton.Save).click()

    assert dialog.result() == QDialog.DialogCode.Accepted
    assert store.load_values()["llm_provider"] == "mock"
