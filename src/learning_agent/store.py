"""SQLite snapshots and immutable, per-session event sequences."""

import sqlite3
from pathlib import Path

from .models import Attempt, Course


class SessionError(Exception):
    """The selected session cannot accept the requested operation."""


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY,
                snapshot TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS attempts (
                course_id INTEGER NOT NULL REFERENCES courses(id),
                sequence INTEGER NOT NULL,
                record TEXT NOT NULL,
                PRIMARY KEY (course_id, sequence)
            );
        """)

    def close(self):
        self.db.close()

    def create(self, course: Course) -> int:
        with self.db:
            row = self.db.execute(
                "INSERT INTO courses(snapshot) VALUES (?)", (course.model_dump_json(),)
            )
            return row.lastrowid

    def ids(self) -> list[int]:
        return [row[0] for row in self.db.execute("SELECT id FROM courses ORDER BY id DESC")]

    def load(self, course_id: int) -> tuple[Course, list[Attempt]]:
        row = self.db.execute(
            "SELECT snapshot FROM courses WHERE id=?", (course_id,)
        ).fetchone()
        if row is None:
            raise SessionError(
                f"No session {course_id}. Use 'learn list' to see saved sessions."
            )
        rows = self.db.execute(
            "SELECT record FROM attempts WHERE course_id=? ORDER BY sequence", (course_id,)
        )
        return Course.model_validate_json(row[0]), [
            Attempt.model_validate_json(r[0]) for r in rows
        ]

    def append(self, course_id: int, sequence: int, attempt: Attempt):
        try:
            with self.db:
                self.db.execute(
                    "INSERT INTO attempts(course_id, sequence, record) VALUES (?, ?, ?)",
                    (course_id, sequence, attempt.model_dump_json()),
                )
        except sqlite3.IntegrityError:
            raise SessionError(
                "Progress changed in another window. Resume to reload."
            ) from None
