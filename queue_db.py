"""Wspólna logika kolejki opartej na bazie SQLite.

Każdy wiersz tabeli jobs to jedna praca (np. jedna rozmowa telefoniczna)
o statusie: pending, in_progress albo done.
Pobranie pracy odbywa się w transakcji BEGIN IMMEDIATE, więc kilku
konsumerów nie pobierze tej samej pracy.
"""
import sqlite3
from datetime import datetime

DB_FILE = "queue.db"

PENDING = "pending"
IN_PROGRESS = "in_progress"
DONE = "done"


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    # isolation_level=None - transakcje sterujemy ręcznie (BEGIN/COMMIT)
    conn = sqlite3.connect(DB_FILE, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT NOT NULL DEFAULT 'pending',
            consumer TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    return conn


def add_job(conn: sqlite3.Connection) -> int:
    """Dodaje nową pracę ze statusem pending i zwraca jej id."""
    cursor = conn.execute(
        "INSERT INTO jobs (status, created_at, updated_at) VALUES (?, ?, ?)",
        (PENDING, now(), now()),
    )
    return cursor.lastrowid


def take_job(conn: sqlite3.Connection, consumer: str) -> sqlite3.Row | None:
    """Pobiera pierwszą pracę pending i zmienia jej status na in_progress."""
    # BEGIN IMMEDIATE od razu blokuje bazę do zapisu - inny konsumer
    # poczeka, aż skończymy, i nie zobaczy tej samej pracy jako pending
    conn.execute("BEGIN IMMEDIATE")
    try:
        job = conn.execute(
            "SELECT * FROM jobs WHERE status = ? ORDER BY id LIMIT 1",
            (PENDING,),
        ).fetchone()
        if job is not None:
            conn.execute(
                "UPDATE jobs SET status = ?, consumer = ?, updated_at = ? "
                "WHERE id = ?",
                (IN_PROGRESS, consumer, now(), job["id"]),
            )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    return job


def finish_job(conn: sqlite3.Connection, job_id: int) -> None:
    """Oznacza pracę jako done."""
    conn.execute(
        "UPDATE jobs SET status = ?, updated_at = ? WHERE id = ?",
        (DONE, now(), job_id),
    )
