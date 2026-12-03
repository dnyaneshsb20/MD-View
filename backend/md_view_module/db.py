from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

DB_PATH = (
    Path(__file__).resolve().parents[2] / "database" / "car_scrapping_export.db"
)


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection configured with Row factory."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database file not found at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    """Yield a managed SQLite connection and close it on exit."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
