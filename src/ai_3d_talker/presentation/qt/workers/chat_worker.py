"""Run one streaming Agent request outside the GUI thread."""

from __future__ import annotations

import logging

from PySide6.QtCore import QObject, QThread, Signal, Slot

from ai_3d_talker.application import AgentFacade
from ai_3d_talker.domain.errors import AI3DTalkerError, RequestCancelledError


class ChatWorker(QObject):
    """Bridge Agent streaming events to queued Qt signals."""

    chunk_received = Signal(str)
    completed = Signal()
    cancelled = Signal()
    failed = Signal(str, str)
    finished = Signal()

    def __init__(self, agent: AgentFacade, conversation_id: str, message: str) -> None:
        super().__init__()
        self._agent = agent
        self._conversation_id = conversation_id
        self._message = message

    def _should_cancel(self) -> bool:
        return QThread.currentThread().isInterruptionRequested()

    @Slot()
    def run(self) -> None:
        try:
            for chunk in self._agent.stream_chat(
                self._message,
                self._conversation_id,
                should_cancel=self._should_cancel,
            ):
                if chunk.content:
                    self.chunk_received.emit(chunk.content)
            self.completed.emit()
        except RequestCancelledError:
            self.cancelled.emit()
        except AI3DTalkerError as error:
            logging.getLogger("ai_3d_talker.qt.worker").warning(
                "Chat request failed code=%s detail=%s", error.code, str(error)
            )
            self.failed.emit(error.code, error.user_message)
        except Exception:
            logging.getLogger("ai_3d_talker.qt.worker").exception("Unexpected chat worker error")
            self.failed.emit("AI3D_UNEXPECTED", "发生未预期错误，请查看日志后重试。")
        finally:
            self.finished.emit()
