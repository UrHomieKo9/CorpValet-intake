"""
database.py
Small SQLite data-access layer for the CorpValet client intake app.

No ORM on purpose: the schema is one table, and raw sqlite3 keeps the
mapping between the form, the row, and the generated document obvious
for anyone reading this for the first time.
"""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "corpvalet.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create the submissions table if it doesn't already exist."""
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id                          INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name                   TEXT NOT NULL,
                email                       TEXT NOT NULL,
                business_name               TEXT NOT NULL,
                entity_type                 TEXT NOT NULL,
                state_of_formation          TEXT NOT NULL,
                registered_agent_required   TEXT NOT NULL,
                submitted_at                TEXT NOT NULL,
                email_status                TEXT NOT NULL DEFAULT 'pending'
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def insert_submission(data: dict) -> tuple[int, str]:
    """Insert a validated submission dict, return (new id, submitted_at)."""
    submitted_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO submissions (
                full_name, email, business_name, entity_type,
                state_of_formation, registered_agent_required, submitted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["full_name"],
                data["email"],
                data["business_name"],
                data["entity_type"],
                data["state_of_formation"],
                data["registered_agent_required"],
                submitted_at,
            ),
        )
        conn.commit()
        return cur.lastrowid, submitted_at
    finally:
        conn.close()


def update_email_status(submission_id: int, status: str) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE submissions SET email_status = ? WHERE id = ?",
            (status, submission_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_all_submissions() -> list[sqlite3.Row]:
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM submissions ORDER BY id DESC"
        ).fetchall()
    finally:
        conn.close()


def get_submission(submission_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM submissions WHERE id = ?", (submission_id,)
        ).fetchone()
    finally:
        conn.close()
