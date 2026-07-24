"""Scrollable collection of chat bubbles."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget

from ai_3d_talker.domain.entities import MessageRole
from ai_3d_talker.presentation.qt.widgets.chat_bubble import ChatBubble


class ChatTranscript(QScrollArea):
    """Display messages and keep the newest response visible."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget(self)
        self._layout = QVBoxLayout(self._container)
        self._layout.setContentsMargins(12, 16, 12, 16)
        self._layout.setSpacing(2)
        self._layout.addStretch(1)
        self.setWidget(self._container)
        self._bubbles: list[ChatBubble] = []

    @property
    def message_count(self) -> int:
        return len(self._bubbles)

    def add_message(self, role: MessageRole, content: str) -> ChatBubble:
        bubble = ChatBubble(role, content, self._container)
        self._layout.insertWidget(self._layout.count() - 1, bubble)
        self._bubbles.append(bubble)
        self.scroll_to_bottom()
        return bubble

    def clear_messages(self) -> None:
        for bubble in self._bubbles:
            self._layout.removeWidget(bubble)
            bubble.deleteLater()
        self._bubbles.clear()

    def scroll_to_bottom(self) -> None:
        QTimer.singleShot(0, self._scroll_now)

    def _scroll_now(self) -> None:
        scroll_bar = self.verticalScrollBar()
        scroll_bar.setValue(scroll_bar.maximum())
