"""Primary Windows desktop chat window."""

from __future__ import annotations

from enum import Enum

from PySide6.QtCore import Qt, QThread, Slot
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from ai_3d_talker.application import AgentFacade
from ai_3d_talker.domain.entities import MessageRole
from ai_3d_talker.infrastructure.config import AppSettings, UserSettingsStore
from ai_3d_talker.presentation.qt.settings_dialog import SettingsDialog
from ai_3d_talker.presentation.qt.widgets import ChatBubble, ChatTranscript, MessageInput
from ai_3d_talker.presentation.qt.workers import ChatWorker


class ChatUiState(str, Enum):
    IDLE = "idle"
    STREAMING = "streaming"
    STOPPING = "stopping"


class MainWindow(QMainWindow):
    """A responsive desktop shell that delegates all model work to AgentFacade."""

    def __init__(
        self,
        agent: AgentFacade,
        *,
        settings: AppSettings | None = None,
        settings_store: UserSettingsStore | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._agent = agent
        self._settings = settings
        self._settings_store = settings_store
        self._state = ChatUiState.IDLE
        self._current_conversation_id = ""
        self._active_thread: QThread | None = None
        self._active_worker: ChatWorker | None = None
        self._stream_bubble: ChatBubble | None = None
        self._received_stream_content = False
        self._completion_status = "就绪"
        self._agent_closed = False

        self.setWindowTitle("AI_3D_Talker")
        self.setMinimumSize(900, 620)
        self.resize(1120, 760)
        self._build_ui()
        self._apply_style()

        existing_conversations = self._agent.list_conversations()
        conversation = (
            self._agent.get_conversation(existing_conversations[0].id)
            if existing_conversations
            else self._agent.create_conversation()
        )
        self._current_conversation_id = conversation.id
        self._refresh_conversations(conversation.id)
        self._load_conversation(conversation.id)
        self.message_input.setFocus()

    @property
    def is_busy(self) -> bool:
        return self._state is not ChatUiState.IDLE

    @property
    def current_conversation_id(self) -> str:
        return self._current_conversation_id

    def _build_ui(self) -> None:
        root = QWidget(self)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal, root)
        splitter.setChildrenCollapsible(False)
        root_layout.addWidget(splitter)

        sidebar = QFrame(splitter)
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(220)
        sidebar.setMaximumWidth(320)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(14, 18, 14, 14)

        brand = QLabel("AI_3D_Talker", sidebar)
        brand.setObjectName("brand")
        subtitle = QLabel("多端 AI 数字人基础平台", sidebar)
        subtitle.setObjectName("subtitle")
        self.new_chat_button = QPushButton("＋  新建对话", sidebar)
        self.new_chat_button.setObjectName("primaryButton")
        self.settings_button = QPushButton("⚙  模型设置", sidebar)
        self.settings_button.setObjectName("secondaryButton")
        self.settings_button.setEnabled(
            self._settings is not None and self._settings_store is not None
        )
        self.session_list = QListWidget(sidebar)
        self.session_list.setObjectName("sessionList")
        self.session_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        history_actions = QHBoxLayout()
        self.delete_chat_button = QPushButton("删除当前", sidebar)
        self.delete_chat_button.setObjectName("dangerTextButton")
        self.clear_history_button = QPushButton("清空记录", sidebar)
        self.clear_history_button.setObjectName("dangerTextButton")
        history_actions.addWidget(self.delete_chat_button)
        history_actions.addWidget(self.clear_history_button)

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(12)
        sidebar_layout.addWidget(self.new_chat_button)
        sidebar_layout.addWidget(self.settings_button)
        sidebar_layout.addSpacing(8)
        sidebar_layout.addWidget(self.session_list, 1)
        sidebar_layout.addLayout(history_actions)

        chat_panel = QFrame(splitter)
        chat_panel.setObjectName("chatPanel")
        chat_layout = QVBoxLayout(chat_panel)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        chat_layout.setSpacing(0)

        header = QFrame(chat_panel)
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 14, 22, 14)
        title = QLabel("AI 助手", header)
        title.setObjectName("headerTitle")
        self.provider_label = QLabel(f"● {self._agent.provider_name.upper()}", header)
        self.provider_label.setObjectName("providerBadge")
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(self.provider_label)

        self.transcript = ChatTranscript(chat_panel)

        composer = QFrame(chat_panel)
        composer.setObjectName("composer")
        composer_layout = QHBoxLayout(composer)
        composer_layout.setContentsMargins(20, 12, 20, 10)
        composer_layout.setSpacing(10)
        self.message_input = MessageInput(composer)
        action_layout = QVBoxLayout()
        self.send_button = QPushButton("发送", composer)
        self.send_button.setObjectName("sendButton")
        self.stop_button = QPushButton("停止", composer)
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)
        action_layout.addWidget(self.send_button)
        action_layout.addWidget(self.stop_button)
        composer_layout.addWidget(self.message_input, 1)
        composer_layout.addLayout(action_layout)

        self.status_label = QLabel("就绪", chat_panel)
        self.status_label.setObjectName("statusLabel")
        self.status_label.setContentsMargins(22, 0, 22, 10)

        chat_layout.addWidget(header)
        chat_layout.addWidget(self.transcript, 1)
        chat_layout.addWidget(composer)
        chat_layout.addWidget(self.status_label)

        splitter.addWidget(sidebar)
        splitter.addWidget(chat_panel)
        splitter.setSizes([260, 860])
        self.setCentralWidget(root)

        self.new_chat_button.clicked.connect(self._new_conversation)
        self.settings_button.clicked.connect(self._open_settings)
        self.delete_chat_button.clicked.connect(self._delete_current_conversation)
        self.clear_history_button.clicked.connect(self._clear_history)
        self.session_list.currentItemChanged.connect(self._on_session_changed)
        self.message_input.send_requested.connect(self._send_message)
        self.send_button.clicked.connect(self._send_message)
        self.stop_button.clicked.connect(self._stop_generation)

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, #chatPanel { background: #f5f7fb; color: #172033; }
            #sidebar { background: #111827; border: none; }
            #brand { color: #f9fafb; font-size: 20px; font-weight: 700; }
            #subtitle { color: #9ca3af; font-size: 12px; }
            #primaryButton, #sendButton {
                background: #5b5ce2; color: white; border: none; border-radius: 8px;
                padding: 10px 14px; font-weight: 600;
            }
            #primaryButton:hover, #sendButton:hover { background: #4b4cca; }
            #primaryButton:disabled, #sendButton:disabled { background: #9ca3af; }
            #secondaryButton {
                background: transparent; color: #d1d5db; border: 1px solid #374151;
                border-radius: 8px; padding: 9px 14px;
            }
            #secondaryButton:hover { background: #1f2937; color: white; }
            #secondaryButton:disabled { color: #6b7280; }
            #dangerTextButton {
                background: transparent; color: #9ca3af; border: none; padding: 6px;
            }
            #dangerTextButton:hover { color: #fca5a5; }
            #stopButton {
                background: #ffffff; color: #b42318; border: 1px solid #f3b6b2;
                border-radius: 8px; padding: 9px 14px;
            }
            #stopButton:disabled { color: #9ca3af; border-color: #d1d5db; }
            #sessionList {
                background: transparent; color: #d1d5db; border: none; outline: none;
            }
            #sessionList::item { padding: 10px; border-radius: 7px; }
            #sessionList::item:selected { background: #263244; color: white; }
            #header { background: white; border-bottom: 1px solid #e5e7eb; }
            #headerTitle { font-size: 18px; font-weight: 700; }
            #providerBadge {
                color: #166534; background: #dcfce7; border-radius: 10px;
                padding: 5px 10px; font-size: 11px; font-weight: 700;
            }
            #composer { background: #f5f7fb; }
            QTextEdit {
                background: white; border: 1px solid #d7dce5; border-radius: 10px;
                padding: 10px; selection-background-color: #c7d2fe; font-size: 14px;
            }
            QTextEdit:focus { border: 1px solid #6366f1; }
            #assistantBubble { background: white; border: 1px solid #e5e7eb; border-radius: 12px; }
            #userBubble { background: #e0e7ff; border: 1px solid #c7d2fe; border-radius: 12px; }
            #bubbleRole { color: #667085; font-size: 11px; font-weight: 700; }
            #bubbleContent { color: #172033; font-size: 14px; }
            #statusLabel { color: #667085; font-size: 11px; }
            """
        )

    def _set_state(self, state: ChatUiState, status_text: str) -> None:
        self._state = state
        busy = state is not ChatUiState.IDLE
        self.message_input.setEnabled(not busy)
        self.send_button.setEnabled(not busy)
        self.new_chat_button.setEnabled(not busy)
        self.settings_button.setEnabled(
            not busy and self._settings is not None and self._settings_store is not None
        )
        self.session_list.setEnabled(not busy)
        self.delete_chat_button.setEnabled(not busy)
        self.clear_history_button.setEnabled(not busy)
        self.stop_button.setEnabled(state is ChatUiState.STREAMING)
        self.status_label.setText(status_text)

    def _refresh_conversations(self, selected_id: str) -> None:
        self.session_list.blockSignals(True)
        self.session_list.clear()
        selected_item: QListWidgetItem | None = None
        for summary in self._agent.list_conversations():
            item = QListWidgetItem(summary.title)
            item.setData(Qt.ItemDataRole.UserRole, summary.id)
            item.setToolTip(f"{summary.message_count} 条消息")
            self.session_list.addItem(item)
            if summary.id == selected_id:
                selected_item = item
        if selected_item is not None:
            self.session_list.setCurrentItem(selected_item)
        self.session_list.blockSignals(False)

    def _load_conversation(self, conversation_id: str) -> None:
        conversation = self._agent.get_conversation(conversation_id)
        self._current_conversation_id = conversation.id
        self.transcript.clear_messages()
        for message in conversation.messages:
            self.transcript.add_message(message.role, message.content)

    @Slot()
    def _new_conversation(self) -> None:
        conversation = self._agent.create_conversation()
        self._refresh_conversations(conversation.id)
        self._load_conversation(conversation.id)
        self.message_input.setFocus()

    @Slot()
    def _open_settings(self) -> None:
        if self._settings is None or self._settings_store is None or self.is_busy:
            return
        dialog = SettingsDialog(self._settings, self._settings_store, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(
                self,
                "设置已保存",
                "设置已安全保存。请重启 AI_3D_Talker 使新模型配置生效。",
            )

    @Slot()
    def _delete_current_conversation(self) -> None:
        if self.is_busy or not self._current_conversation_id:
            return
        answer = QMessageBox.question(
            self,
            "删除当前对话",
            "确定删除当前对话及其全部消息吗？此操作不可撤销。",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._agent.delete_conversation(self._current_conversation_id)
        remaining = self._agent.list_conversations()
        conversation = (
            self._agent.get_conversation(remaining[0].id)
            if remaining
            else self._agent.create_conversation()
        )
        self._refresh_conversations(conversation.id)
        self._load_conversation(conversation.id)

    @Slot()
    def _clear_history(self) -> None:
        if self.is_busy:
            return
        answer = QMessageBox.question(
            self,
            "清空全部记录",
            "确定清空全部本地聊天记录吗？此操作不可撤销。",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._agent.clear_conversations()
        conversation = self._agent.create_conversation()
        self._refresh_conversations(conversation.id)
        self._load_conversation(conversation.id)

    @Slot(QListWidgetItem, QListWidgetItem)
    def _on_session_changed(
        self,
        current: QListWidgetItem | None,
        _: QListWidgetItem | None,
    ) -> None:
        if current is None or self.is_busy:
            return
        conversation_id = str(current.data(Qt.ItemDataRole.UserRole))
        if conversation_id != self._current_conversation_id:
            self._load_conversation(conversation_id)

    @Slot()
    def _send_message(self) -> None:
        message = self.message_input.toPlainText().strip()
        if not message or self.is_busy:
            return

        self.message_input.clear()
        self.transcript.add_message(MessageRole.USER, message)
        self._stream_bubble = self.transcript.add_message(MessageRole.ASSISTANT, "正在思考…")
        self._received_stream_content = False
        self._completion_status = "生成完成"
        self._set_state(ChatUiState.STREAMING, "AI 正在生成回复…")

        thread = QThread(self)
        worker = ChatWorker(self._agent, self._current_conversation_id, message)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.chunk_received.connect(self._on_chunk)
        worker.completed.connect(self._on_completed)
        worker.cancelled.connect(self._on_cancelled)
        worker.failed.connect(self._on_failed)
        # Queue worker destruction while its own event loop still exists. Deferring
        # this until QThread.finished can leave a short teardown race under slower
        # instrumentation such as coverage.py.
        worker.finished.connect(worker.deleteLater)
        worker.finished.connect(thread.quit, Qt.ConnectionType.DirectConnection)
        thread.finished.connect(self._on_thread_finished)
        thread.finished.connect(thread.deleteLater)

        self._active_thread = thread
        self._active_worker = worker
        thread.start()

    @Slot(str)
    def _on_chunk(self, content: str) -> None:
        if self._stream_bubble is None:
            return
        if not self._received_stream_content:
            self._stream_bubble.set_content("")
            self._received_stream_content = True
        self._stream_bubble.append_content(content)
        self.transcript.scroll_to_bottom()

    @Slot()
    def _on_completed(self) -> None:
        self._completion_status = "生成完成"

    @Slot()
    def _on_cancelled(self) -> None:
        self._completion_status = "已停止生成"
        if self._stream_bubble is not None and not self._received_stream_content:
            self._stream_bubble.set_content("已停止生成。")

    @Slot(str, str)
    def _on_failed(self, code: str, message: str) -> None:
        self._completion_status = f"请求失败 · {code}"
        if self._stream_bubble is not None:
            self._stream_bubble.set_content(f"{message}\n错误编号：{code}")

    @Slot()
    def _on_thread_finished(self) -> None:
        # QThread.finished may reach the GUI event loop just before the native
        # thread has completed its final cleanup. Waiting here prevents tests or a
        # fast-closing window from destroying the parent QThread too early.
        if self._active_thread is not None:
            self._active_thread.wait()
        self._active_thread = None
        self._active_worker = None
        self._stream_bubble = None
        self._set_state(ChatUiState.IDLE, self._completion_status)
        self._refresh_conversations(self._current_conversation_id)
        self.message_input.setFocus()

    @Slot()
    def _stop_generation(self) -> None:
        if self._active_thread is None or not self._active_thread.isRunning():
            return
        self._set_state(ChatUiState.STOPPING, "正在停止生成…")
        self._active_thread.requestInterruption()

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._active_thread is not None and self._active_thread.isRunning():
            self._active_thread.requestInterruption()
            if not self._active_thread.wait(3000):
                QMessageBox.information(self, "正在结束请求", "请等待当前模型请求安全结束。")
                event.ignore()
                return
        if not self._agent_closed:
            self._agent.close()
            self._agent_closed = True
        event.accept()
