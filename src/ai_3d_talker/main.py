"""Windows desktop application composition root."""

from __future__ import annotations

import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from ai_3d_talker.bootstrap import build_agent
from ai_3d_talker.domain.errors import AI3DTalkerError
from ai_3d_talker.infrastructure.config import UserSettingsStore, load_settings
from ai_3d_talker.presentation.qt import MainWindow


def main() -> int:
    """Create dependencies and run the PySide6 event loop."""
    existing_app = QApplication.instance()
    app = existing_app if isinstance(existing_app, QApplication) else QApplication(sys.argv)
    app.setApplicationName("AI_3D_Talker")
    app.setOrganizationName("AI_3D_Talker")
    app.setStyle("Fusion")
    app.setFont(QFont("Microsoft YaHei UI", 10))

    try:
        settings = load_settings()
        settings_store = UserSettingsStore(settings.resolved_data_dir)
        agent = build_agent(settings)
    except AI3DTalkerError as error:
        QMessageBox.critical(
            None,
            f"启动失败 · {error.code}",
            error.user_message,
        )
        return 2

    window = MainWindow(agent, settings=settings, settings_store=settings_store)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
