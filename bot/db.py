"""
db.py — SQLite database helpers for ClaudeWhatsApp
Place at: /Volumes/MyDrive/HomeHub/bot/db.py

Handles all reads and writes to tasks.db.
Import this module from main.py — do not run directly.
"""

import sqlite3
import logging
from pathlib import Path
from datetime import datetime

log = logging.getLogger("homehub.db")


def get_db_path():
    """Resolve DB path from env or use default."""
    import os
    base = os.environ.get("BASE_DIR", "/Volumes/MyDrive/HomeHub")
    return Path(base) / "data" / "tasks.db"


def get_conn():
    return sqlite3.connect(get_db_path())


def init(db_path: Path = None):
    """Create all tables if they don't exist."""
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            owner       TEXT,
            due         TEXT,
            done        INTEGER DEFAULT 0,
            created_at  TEXT DEFAULT (datetime('now')),
            completed_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS message_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            sender      TEXT,
            message     TEXT,
            response    TEXT,
            action      TEXT,
            ts          TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS home_memory (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            category    TEXT,
            note        TEXT,
            recorded_at TEXT DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()
    log.info(f"Database initialised at {path}")


# ── Tasks ──────────────────────────────────────────────────────────────────────

def add_task(title: str, owner: str = None, due: str = None) -> int:
    """Insert a new task. Returns the new task ID."""
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, owner, due) VALUES (?, ?, ?)",
            (title, owner, due)
        )
        task_id = cur.lastrowid
    log.info(f"Task #{task_id} added: {title}")
    return task_id


def complete_task(id_or_name) -> bool:
    """Mark a task done by ID (int) or partial name match (str). Returns True if found."""
    with get_conn() as conn:
        if str(id_or_name).isdigit():
            rows = conn.execute(
                "UPDATE tasks SET done=1, completed_at=datetime('now') WHERE id=? AND done=0",
                (int(id_or_name),)
            ).rowcount
        else:
            rows = conn.execute(
                """UPDATE tasks SET done=1, completed_at=datetime('now')
                   WHERE done=0 AND LOWER(title) LIKE LOWER(?)""",
                (f"%{id_or_name}%",)
            ).rowcount
    if rows:
        log.info(f"Task completed: {id_or_name}")
    return rows > 0


def list_tasks(done: bool = False, limit: int = 20) -> list[dict]:
    """Return open (done=False) or completed (done=True) tasks."""
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT id, title, owner, due, created_at
               FROM tasks WHERE done=? ORDER BY id DESC LIMIT ?""",
            (1 if done else 0, limit)
        ).fetchall()
    return [
        {"id": r[0], "title": r[1], "owner": r[2], "due": r[3], "created_at": r[4]}
        for r in rows
    ]


def delete_task(id_or_name) -> bool:
    """Hard-delete a task by ID or name. Returns True if deleted."""
    with get_conn() as conn:
        if str(id_or_name).isdigit():
            rows = conn.execute("DELETE FROM tasks WHERE id=?", (int(id_or_name),)).rowcount
        else:
            rows = conn.execute(
                "DELETE FROM tasks WHERE LOWER(title) LIKE LOWER(?)",
                (f"%{id_or_name}%",)
            ).rowcount
    return rows > 0


# ── Message log ────────────────────────────────────────────────────────────────

def log_message(sender: str, message: str, response: str, action: str = None):
    """Store a message exchange in the log table."""
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO message_log (sender, message, response, action) VALUES (?, ?, ?, ?)",
            (sender, message, response, action)
        )


def recent_messages(limit: int = 10) -> list[dict]:
    """Return the most recent logged exchanges."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT sender, message, response, action, ts FROM message_log ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [
        {"sender": r[0], "message": r[1], "response": r[2], "action": r[3], "ts": r[4]}
        for r in rows
    ]


# ── Home memory ────────────────────────────────────────────────────────────────

def add_memory(note: str, category: str = "general") -> int:
    """Store a home memory note (e.g. 'boiler serviced April 2026')."""
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO home_memory (category, note) VALUES (?, ?)",
            (category, note)
        )
        mem_id = cur.lastrowid
    log.info(f"Memory #{mem_id} stored [{category}]: {note}")
    return mem_id


def search_memory(query: str) -> list[dict]:
    """Full-text search across home memory notes."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, category, note, recorded_at FROM home_memory WHERE note LIKE ? ORDER BY id DESC",
            (f"%{query}%",)
        ).fetchall()
    return [
        {"id": r[0], "category": r[1], "note": r[2], "recorded_at": r[3]}
        for r in rows
    ]


def list_memory(category: str = None, limit: int = 20) -> list[dict]:
    """List home memory entries, optionally filtered by category."""
    with get_conn() as conn:
        if category:
            rows = conn.execute(
                "SELECT id, category, note, recorded_at FROM home_memory WHERE category=? ORDER BY id DESC LIMIT ?",
                (category, limit)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, category, note, recorded_at FROM home_memory ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
    return [
        {"id": r[0], "category": r[1], "note": r[2], "recorded_at": r[3]}
        for r in rows
    ]
