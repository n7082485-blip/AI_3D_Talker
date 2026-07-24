"""SQLite conversation repository with an explicit schema version."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import cast

from ai_3d_talker.domain.entities import ChatMessage, Conversation, MessageRole
from ai_3d_talker.domain.errors import PersistenceError
from ai_3d_talker.domain.ports import ConversationRepository


class SQLiteConversationRepository(ConversationRepository):
    """Persist conversation aggregates in a local WAL-mode SQLite database."""

    SCHEMA_VERSION = 1

    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    def _initialize(self) -> None:
        try:
            with closing(self._connect()) as connection, connection:
                version = cast(int, connection.execute("PRAGMA user_version").fetchone()[0])
                if version > self.SCHEMA_VERSION:
                    raise PersistenceError(
                        f"Database schema {version} is newer than supported {self.SCHEMA_VERSION}."
                    )
                if version == 0:
                    connection.executescript(
                        """
                        CREATE TABLE IF NOT EXISTS conversations (
                            id TEXT PRIMARY KEY,
                            title TEXT NOT NULL,
                            created_at TEXT NOT NULL,
                            updated_at TEXT NOT NULL
                        );
                        CREATE TABLE IF NOT EXISTS messages (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            conversation_id TEXT NOT NULL,
                            position INTEGER NOT NULL,
                            role TEXT NOT NULL,
                            content TEXT NOT NULL,
                            created_at TEXT NOT NULL,
                            metadata_json TEXT NOT NULL DEFAULT '{}',
                            UNIQUE(conversation_id, position),
                            FOREIGN KEY(conversation_id) REFERENCES conversations(id)
                                ON DELETE CASCADE
                        );
                        CREATE INDEX IF NOT EXISTS idx_conversations_updated
                            ON conversations(updated_at DESC);
                        CREATE INDEX IF NOT EXISTS idx_messages_conversation
                            ON messages(conversation_id, position);
                        PRAGMA user_version = 1;
                        """
                    )
                connection.execute("PRAGMA journal_mode = WAL")
        except PersistenceError:
            raise
        except sqlite3.Error as error:
            raise PersistenceError(f"Failed to initialize SQLite database: {error}") from error

    def save(self, conversation: Conversation) -> None:
        try:
            with closing(self._connect()) as connection, connection:
                connection.execute(
                    """
                    INSERT INTO conversations(id, title, created_at, updated_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        title = excluded.title,
                        updated_at = excluded.updated_at
                    """,
                    (
                        conversation.id,
                        conversation.title,
                        conversation.created_at.isoformat(),
                        conversation.updated_at.isoformat(),
                    ),
                )
                connection.execute(
                    "DELETE FROM messages WHERE conversation_id = ?", (conversation.id,)
                )
                connection.executemany(
                    """
                    INSERT INTO messages(
                        conversation_id, position, role, content, created_at, metadata_json
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            conversation.id,
                            position,
                            message.role.value,
                            message.content,
                            message.created_at.isoformat(),
                            json.dumps(dict(message.metadata), ensure_ascii=False, default=str),
                        )
                        for position, message in enumerate(conversation.messages)
                    ],
                )
        except sqlite3.Error as error:
            detail = f"Failed to save conversation {conversation.id}: {error}"
            raise PersistenceError(detail) from error

    def _messages_for(
        self, connection: sqlite3.Connection, conversation_id: str
    ) -> tuple[ChatMessage, ...]:
        rows = connection.execute(
            """
            SELECT role, content, created_at, metadata_json
            FROM messages
            WHERE conversation_id = ?
            ORDER BY position ASC
            """,
            (conversation_id,),
        ).fetchall()
        return tuple(
            ChatMessage(
                role=MessageRole(row["role"]),
                content=row["content"],
                created_at=datetime.fromisoformat(row["created_at"]),
                metadata=cast(dict[str, object], json.loads(row["metadata_json"])),
            )
            for row in rows
        )

    def _from_row(self, connection: sqlite3.Connection, row: sqlite3.Row) -> Conversation:
        conversation_id = cast(str, row["id"])
        return Conversation(
            id=conversation_id,
            title=row["title"],
            messages=self._messages_for(connection, conversation_id),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def get(self, conversation_id: str) -> Conversation | None:
        try:
            with closing(self._connect()) as connection:
                row = connection.execute(
                    "SELECT * FROM conversations WHERE id = ?", (conversation_id,)
                ).fetchone()
                return self._from_row(connection, row) if row is not None else None
        except (sqlite3.Error, ValueError, json.JSONDecodeError) as error:
            detail = f"Failed to read conversation {conversation_id}: {error}"
            raise PersistenceError(detail) from error

    def list_all(self) -> tuple[Conversation, ...]:
        try:
            with closing(self._connect()) as connection:
                rows = connection.execute(
                    "SELECT * FROM conversations ORDER BY updated_at DESC"
                ).fetchall()
                return tuple(self._from_row(connection, row) for row in rows)
        except (sqlite3.Error, ValueError, json.JSONDecodeError) as error:
            raise PersistenceError(f"Failed to list conversations: {error}") from error

    def delete(self, conversation_id: str) -> bool:
        try:
            with closing(self._connect()) as connection, connection:
                cursor = connection.execute(
                    "DELETE FROM conversations WHERE id = ?", (conversation_id,)
                )
                return cursor.rowcount > 0
        except sqlite3.Error as error:
            detail = f"Failed to delete conversation {conversation_id}: {error}"
            raise PersistenceError(detail) from error

    def clear(self) -> None:
        try:
            with closing(self._connect()) as connection, connection:
                connection.execute("DELETE FROM conversations")
        except sqlite3.Error as error:
            raise PersistenceError(f"Failed to clear conversations: {error}") from error
