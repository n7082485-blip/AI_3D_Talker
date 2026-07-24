"""Accessible, selectable chat message bubble."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ai_3d_talker.domain.entities import MessageRole


class ChatBubble(QWidget):
    """Render one user or assistant message with role-specific alignment."""

    def __init__(self, role: MessageRole, content: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._content = content

        outer = QHBoxLayout(self)
        outer.setContentsMargins(12, 5, 12, 5)
        outer.setSpacing(10)

        frame = QFrame(self)
        frame.setObjectName("userBubble" if role is MessageRole.USER else "assistantBubble")
        frame.setMaximumWidth(720)
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(14, 10, 14, 10)

        role_label = QLabel("你" if role is MessageRole.USER else "AI 助手", frame)
        role_label.setObjectName("bubbleRole")
        self.content_label = QLabel(content, frame)
        self.content_label.setObjectName("bubbleContent")
        self.content_label.setWordWrap(True)
        self.content_label.setTextFormat(Qt.TextFormat.PlainText)
        self.content_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        frame_layout.addWidget(role_label)
        frame_layout.addWidget(self.content_label)

        if role is MessageRole.USER:
            outer.addStretch(1)
            outer.addWidget(frame)
        else:
            outer.addWidget(frame)
            outer.addStretch(1)

    @property
    def content(self) -> str:
        return self._content

    def set_content(self, content: str) -> None:
        self._content = content
        self.content_label.setText(content)

    def append_content(self, content: str) -> None:
        self.set_content(self._content + content)
