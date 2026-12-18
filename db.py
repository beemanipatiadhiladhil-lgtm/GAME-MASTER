import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from uuid import uuid4


DATABASE_PATH = Path(__file__).with_name("game_master.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS adventures (
    adventure_id TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'completed')),
    game_state_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    message_id TEXT PRIMARY KEY NOT NULL,
    adventure_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (adventure_id)
        REFERENCES adventures (adventure_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_messages_adventure_created
    ON messages (adventure_id, created_at, message_id);
"""


class DatabaseOperationError(RuntimeError):
    """Raised when SQLite cannot complete a database operation."""


@contextmanager
def _connection(db_path: str | Path = DATABASE_PATH) -> Iterator[sqlite3.Connection]:
    try:
        connection = sqlite3.connect(str(db_path))
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            connection.executescript(SCHEMA)
            yield connection
    except sqlite3.Error as error:
        raise DatabaseOperationError("Database operation failed.") from error
    finally:
        if "connection" in locals():
            connection.close()


def initialize_database(db_path: str | Path = DATABASE_PATH) -> None:
    """Create the tables and index if they do not already exist."""
    with _connection(db_path):
        pass


def create_adventure(
    adventure_id: str,
    title: str,
    status: str,
    game_state: dict,
    db_path: str | Path = DATABASE_PATH,
    opening_message: str | None = None,
) -> None:
    """Insert an adventure and, when provided, its opening message atomically."""
    if not isinstance(game_state, dict):
        raise ValueError("Game state must be a dictionary.")

    game_state_json = json.dumps(game_state)
    with _connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO adventures (
                adventure_id, title, status, game_state_json
            ) VALUES (?, ?, ?, ?)
            """,
            (adventure_id, title, status, game_state_json),
        )
        if opening_message is not None:
            _insert_message(connection, adventure_id, "assistant", opening_message)


def get_adventure(
    adventure_id: str,
    db_path: str | Path = DATABASE_PATH,
) -> dict | None:
    """Return one adventure with its game state decoded, or None if absent."""
    with _connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT adventure_id, title, status, game_state_json, created_at, updated_at
            FROM adventures
            WHERE adventure_id = ?
            """,
            (adventure_id,),
        ).fetchone()

    if row is None:
        return None

    adventure = dict(row)
    adventure["game_state"] = json.loads(adventure.pop("game_state_json"))
    return adventure


def list_adventures(db_path: str | Path = DATABASE_PATH) -> list[dict]:
    """Return adventures newest first for the adventure selector."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT adventure_id, title, status, created_at, updated_at
            FROM adventures
            ORDER BY updated_at DESC, adventure_id
            """
        ).fetchall()

    return [dict(row) for row in rows]


def update_adventure(
    adventure_id: str,
    game_state: dict,
    status: str,
    db_path: str | Path = DATABASE_PATH,
) -> None:
    """Update an adventure's state and status."""
    if not isinstance(game_state, dict):
        raise ValueError("Game state must be a dictionary.")

    with _connection(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE adventures
            SET game_state_json = ?, status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE adventure_id = ?
            """,
            (json.dumps(game_state), status, adventure_id),
        )
        if cursor.rowcount == 0:
            raise LookupError("Adventure not found.")


def add_message(
    adventure_id: str,
    role: str,
    content: str,
    db_path: str | Path = DATABASE_PATH,
) -> str:
    """Save a chat or tool message and return its generated ID."""
    with _connection(db_path) as connection:
        message_id = _insert_message(connection, adventure_id, role, content)

    return message_id


def add_message_pair(
    adventure_id: str,
    user_content: str,
    assistant_content: str,
    db_path: str | Path = DATABASE_PATH,
) -> tuple[str, str]:
    """Save both sides of a successful turn in one transaction."""
    with _connection(db_path) as connection:
        user_message_id = _insert_message(
            connection, adventure_id, "user", user_content
        )
        assistant_message_id = _insert_message(
            connection, adventure_id, "assistant", assistant_content
        )

    return user_message_id, assistant_message_id


def _insert_message(
    connection: sqlite3.Connection,
    adventure_id: str,
    role: str,
    content: str,
) -> str:
    message_id = str(uuid4())
    connection.execute(
        """
        INSERT INTO messages (message_id, adventure_id, role, content)
        VALUES (?, ?, ?, ?)
        """,
        (message_id, adventure_id, role, content),
    )
    return message_id


def get_messages(
    adventure_id: str,
    db_path: str | Path = DATABASE_PATH,
) -> list[dict]:
    """Return an adventure's messages in chronological order."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT message_id, adventure_id, role, content, created_at
            FROM messages
            WHERE adventure_id = ?
            ORDER BY created_at, rowid
            """,
            (adventure_id,),
        ).fetchall()

    return [dict(row) for row in rows]
