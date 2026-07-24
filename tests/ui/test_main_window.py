from pytestqt.qtbot import QtBot

from ai_3d_talker.application import AgentFacade, ConversationService
from ai_3d_talker.infrastructure.llm import MockLLMProvider
from ai_3d_talker.infrastructure.persistence import InMemoryConversationRepository
from ai_3d_talker.presentation.qt import MainWindow


def build_window(*, delay_seconds: float = 0.001, chunk_size: int = 2) -> MainWindow:
    agent = AgentFacade(
        MockLLMProvider(delay_seconds=delay_seconds, chunk_size=chunk_size),
        ConversationService(InMemoryConversationRepository()),
    )
    return MainWindow(agent)


def test_main_window_starts_in_ready_state(qtbot: QtBot) -> None:
    window = build_window()
    qtbot.addWidget(window)
    window.show()

    assert window.is_busy is False
    assert window.provider_label.text() == "● MOCK"
    assert window.transcript.message_count == 0
    assert window.send_button.isEnabled() is True
    assert window.stop_button.isEnabled() is False


def test_main_window_streams_without_blocking_ui(qtbot: QtBot) -> None:
    window = build_window()
    qtbot.addWidget(window)
    window.show()
    window.message_input.setPlainText("桌面测试")

    window.send_button.click()
    assert window.is_busy is True

    qtbot.waitUntil(lambda: not window.is_busy, timeout=5_000)

    conversation = window._agent.get_conversation(window.current_conversation_id)
    assert window.transcript.message_count == 2
    assert len(conversation.messages) == 2
    assert "桌面测试" in conversation.messages[-1].content


def test_main_window_can_cancel_stream(qtbot: QtBot) -> None:
    window = build_window(delay_seconds=0.02, chunk_size=1)
    qtbot.addWidget(window)
    window.show()
    window.message_input.setPlainText("需要停止的长消息")
    window.send_button.click()

    qtbot.waitUntil(lambda: window.stop_button.isEnabled(), timeout=1_000)
    window.stop_button.click()
    qtbot.waitUntil(lambda: not window.is_busy, timeout=5_000)

    assert "停止" in window.status_label.text()
    assert window._active_thread is None
    assert window._active_worker is None
