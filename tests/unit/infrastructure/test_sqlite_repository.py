import sqlite3
from pathlib import Path

import pytest

from ai_3d_talker.domain.entities import ChatMessage, Conversation, MessageRole
from ai_3d_talker.domain.errors import PersistenceError
from ai_3d_talker.infrastructure.persistence import SQLiteConversationRepository


def test_sqlite_repository_persists_across_instances(tmp_path: Path) -> None:
    database_path = tmp_path / "data" / "conversations.db"
    first_repository = SQLiteConversationRepository(database_path)
    conversation = Conversation(title="持久化测试").append(
        ChatMessage(MessageRole.USER, "重启后仍然存在")
    )
    first_repository.save(conversation)

    second_repository = SQLiteConversationRepository(database_path)
    restored = second_repository.get(conversation.id)

    assert restored == conversation
    assert second_repository.list_all() == (conversation,)
    assert second_repository.delete(conversation.id) is True
    assert second_repository.get(conversation.id) is None


def test_sqlite_repository_rejects_newer_schema(tmp_path: Path) -> None:
    database_path = tmp_path / "future.db"
    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA user_version = 999")

    with pytest.raises(PersistenceError, match="newer"):
        SQLiteConversationRepository(database_path)
