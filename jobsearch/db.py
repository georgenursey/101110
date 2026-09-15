import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "jobs.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                source          TEXT    NOT NULL,
                url             TEXT,
                title           TEXT    NOT NULL DEFAULT '',
                company         TEXT    NOT NULL DEFAULT '',
                location        TEXT    NOT NULL DEFAULT '',
                remote_type     TEXT    NOT NULL DEFAULT 'unknown',
                engagement_type TEXT    NOT NULL DEFAULT 'unknown',
                day_rate        TEXT    NOT NULL DEFAULT '',
                raw_text        TEXT    NOT NULL DEFAULT '',
                notes           TEXT    NOT NULL DEFAULT '',
                score           INTEGER NOT NULL DEFAULT 0,
                score_reasons   TEXT    NOT NULL DEFAULT '',
                stage           TEXT    NOT NULL DEFAULT 'sourced',
                added_at        TEXT    NOT NULL DEFAULT (datetime('now')),
                updated_at      TEXT    NOT NULL DEFAULT (datetime('now'))
            )
        """)


def add_job(**fields) -> int:
    fields.setdefault("source", "other")
    cols = ", ".join(fields)
    placeholders = ", ".join("?" for _ in fields)
    with _connect() as conn:
        cur = conn.execute(
            f"INSERT INTO jobs ({cols}) VALUES ({placeholders})",
            list(fields.values()),
        )
        return cur.lastrowid


def get_job(job_id: int) -> dict | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    return dict(row) if row else None


def list_jobs(stage: str | None = None, source: str | None = None, min_score: int | None = None) -> list[dict]:
    query = "SELECT * FROM jobs WHERE 1=1"
    params: list = []
    if stage:
        query += " AND stage=?"
        params.append(stage)
    if source:
        query += " AND source=?"
        params.append(source)
    if min_score is not None:
        query += " AND score>=?"
        params.append(min_score)
    query += " ORDER BY score DESC, added_at DESC"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def update_job(job_id: int, **fields) -> bool:
    if not fields:
        return False
    fields["updated_at"] = "datetime('now')"
    set_clause = ", ".join(
        f"{k}=datetime('now')" if v == "datetime('now')" else f"{k}=?"
        for k, v in fields.items()
    )
    values = [v for v in fields.values() if v != "datetime('now')"] + [job_id]
    with _connect() as conn:
        cur = conn.execute(f"UPDATE jobs SET {set_clause} WHERE id=?", values)
    return cur.rowcount > 0


def delete_job(job_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM jobs WHERE id=?", (job_id,))
    return cur.rowcount > 0
