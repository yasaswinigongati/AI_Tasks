"""SQLite storage for classified complaints."""
import sqlite3
from contextlib import closing
from pathlib import Path

from models import ComplaintResult

DB_PATH = Path(__file__).parent / "database" / "maintenance.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS maintenance_complaints (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint     TEXT NOT NULL,
    category      TEXT NOT NULL
                  CHECK (category IN ('Electrical','Mechanical','Sensor','Unknown')),
    priority      TEXT NOT NULL CHECK (priority IN ('Low','Medium','High')),
    reason        TEXT,
    classified_by TEXT NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
)
"""


def connect(db_path=DB_PATH) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute(SCHEMA)
    return connection


def save(result: ComplaintResult, db_path=DB_PATH) -> int:
    with closing(connect(db_path)) as connection, connection:
        # "?" placeholders prevent SQL injection.
        cursor = connection.execute(
            "INSERT INTO maintenance_complaints "
            "(complaint, category, priority, reason, classified_by) "
            "VALUES (?, ?, ?, ?, ?)",
            (result.complaint, result.category.value, result.priority.value,
             result.reason, result.classified_by),
        )
        return cursor.lastrowid


def fetch_all(db_path=DB_PATH) -> list[dict]:
    with closing(connect(db_path)) as connection:
        rows = connection.execute(
            "SELECT * FROM maintenance_complaints ORDER BY id").fetchall()
        return [dict(row) for row in rows]
