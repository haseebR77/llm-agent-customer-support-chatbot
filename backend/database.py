"""SQLite persistence for chat logs."""

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Project root: backend/ -> parent
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_DB_PATH = _PROJECT_ROOT / "data" / "support_chat.db"

_db_path_override: Optional[Path] = None


def get_db_path() -> Path:
    env = os.environ.get("SUPPORT_CHATBOT_DB")
    if env:
        return Path(env)
    return _db_path_override or _DEFAULT_DB_PATH


def set_db_path_for_testing(path: Optional[Path]) -> None:
    """Allow tests to use a temporary database file."""
    global _db_path_override
    _db_path_override = path


def init_db(db_path: Optional[Path] = None) -> None:
    """Create the database file and chat_logs table if they do not exist."""
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                detected_intent TEXT NOT NULL,
                confidence REAL NOT NULL,
                bot_response TEXT NOT NULL,
                escalated INTEGER NOT NULL,
                ticket_id TEXT,
                timestamp TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_chat_log(
    user_message: str,
    detected_intent: str,
    confidence: float,
    bot_response: str,
    escalated: bool,
    ticket_id: Optional[str],
    db_path: Optional[Path] = None,
) -> int:
    """Insert one chat row; returns new row id."""
    path = db_path or get_db_path()
    init_db(path)
    ts = datetime.now(timezone.utc).isoformat()
    conn = sqlite3.connect(path)
    try:
        cur = conn.execute(
            """
            INSERT INTO chat_logs
            (user_message, detected_intent, confidence, bot_response, escalated, ticket_id, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_message,
                detected_intent,
                confidence,
                bot_response,
                1 if escalated else 0,
                ticket_id,
                ts,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def get_all_logs(db_path: Optional[Path] = None) -> list[dict[str, Any]]:
    """Return all chat logs as dictionaries (newest first)."""
    path = db_path or get_db_path()
    if not path.exists():
        return []
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT id, user_message, detected_intent, confidence, bot_response, escalated, ticket_id, timestamp "
            "FROM chat_logs ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
