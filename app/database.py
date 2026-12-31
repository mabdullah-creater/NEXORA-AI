
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "nexora.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():

    with get_connection() as connection:

        # Conversations table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Conversation',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        # Long-term AI memory table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()


def create_conversation(title="New Conversation"):

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO conversations (title)
            VALUES (?)
            """,
            (title,)
        )

        return cursor.lastrowid


def update_conversation_title(conversation_id, title):

    clean_title = " ".join(title.split()).strip()

    if not clean_title:
        return

    with get_connection() as connection:

        connection.execute(
            """
            UPDATE conversations
            SET title = ?
            WHERE id = ?
            """,
            (clean_title[:60], conversation_id)
        )

        connection.commit()


def save_message(conversation_id, role, content):

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role")

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO messages
            (conversation_id, role, content)
            VALUES (?, ?, ?)
            """,
            (conversation_id, role, content)
        )

        connection.commit()


def get_conversation_messages(conversation_id):

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_all_conversations():

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


# Save a long-term memory
def save_memory(memory):

    clean_memory = " ".join(memory.split()).strip()

    if not clean_memory:
        return

    with get_connection() as connection:

        connection.execute(
            """
            INSERT OR IGNORE INTO memories (memory)
            VALUES (?)
            """,
            (clean_memory,)
        )

        connection.commit()


# Retrieve all saved memories
def get_all_memories():

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT id, memory, created_at
            FROM memories
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


# Delete a saved memory
def delete_memory(memory_id):

    with get_connection() as connection:

        connection.execute(
            """
            DELETE FROM memories
            WHERE id = ?
            """,
            (memory_id,)
        )

        connection.commit()
