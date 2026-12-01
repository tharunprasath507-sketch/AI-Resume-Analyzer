import sqlite3
from pathlib import Path

from app.config import BACKEND_DIR, DATABASE_URL

if not DATABASE_URL.startswith("sqlite:///"):
    raise RuntimeError("This application currently supports SQLite only.")

database_path = DATABASE_URL.removeprefix("sqlite:///")
if database_path != ":memory:" and not Path(database_path).is_absolute():
    database_path = str(BACKEND_DIR / database_path)


def connect_database(path: str | None = None) -> sqlite3.Connection:
    selected_path = path or database_path
    if selected_path != ":memory:":
        Path(selected_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(selected_path, timeout=30, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(path: str | None = None) -> None:
    db = connect_database(path)
    try:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                filename TEXT NOT NULL,
                score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
                details TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS ix_analyses_user_created
            ON analyses(user_id, created_at DESC);
            """
        )
        db.commit()
    finally:
        db.close()


def get_db():
    db = connect_database()
    try:
        yield db
    finally:
        db.close()
