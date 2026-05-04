import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("posts.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scheduled_posts (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                image_url     TEXT    NOT NULL,
                caption       TEXT    NOT NULL,
                scheduled_time TEXT   NOT NULL,
                status        TEXT    NOT NULL DEFAULT 'pending',
                creation_id   TEXT,
                post_id       TEXT,
                error_message TEXT,
                created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
            )
        """)


def add_post(image_url: str, caption: str, scheduled_time: datetime) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO scheduled_posts (image_url, caption, scheduled_time) VALUES (?, ?, ?)",
            (image_url, caption, scheduled_time.strftime("%Y-%m-%d %H:%M:%S")),
        )
        return cur.lastrowid


def list_posts() -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM scheduled_posts ORDER BY scheduled_time"
        ).fetchall()
    return [dict(r) for r in rows]


def get_due_posts(before: datetime) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM scheduled_posts WHERE status='pending' AND scheduled_time <= ? ORDER BY scheduled_time",
            (before.strftime("%Y-%m-%d %H:%M:%S"),),
        ).fetchall()
    return [dict(r) for r in rows]


def update_post(post_id: int, **fields):
    if not fields:
        return
    placeholders = ", ".join(f"{k}=?" for k in fields)
    values = list(fields.values()) + [post_id]
    with _connect() as conn:
        conn.execute(
            f"UPDATE scheduled_posts SET {placeholders} WHERE id=?",
            values,
        )


def remove_post(post_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM scheduled_posts WHERE id=?", (post_id,))
    return cur.rowcount > 0
