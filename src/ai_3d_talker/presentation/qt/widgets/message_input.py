"""Multiline composer with Enter-to-send behavior."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QTextEdit, QWidget


class MessageInput(QTextEdit):
    """Send on Enter while preserving Shift+Enter for line breaks."""

    send_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAcceptRichText(False)
        self.setPlaceholderText("输入消息…  Enter 发送，Shift+Enter 换行")
        self.setMinimumHeight(72)
        self.setMaximumHeight(150)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        is_enter = event.key() in {Qt.Key.Key_Return, Qt.Key.Key_Enter}
        has_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        if is_enter and not has_shift:
            self.send_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)
