import os
import sqlite3
from datetime import date, timedelta


DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studybuddy.db")


def get_db_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject TEXT,
                description TEXT,
                due_date TEXT,
                priority TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            "UPDATE tasks SET subject = ? WHERE subject = ?",
            ("Maths", "Math"),
        )
        connection.execute(
            "UPDATE tasks SET subject = ? WHERE subject = ?",
            ("Social Science", "History"),
        )
        connection.execute(
            "UPDATE tasks SET subject = ? WHERE subject = ?",
            ("Computer", "Computer Science"),
        )
        connection.commit()
    finally:
        connection.close()


def seed_sample_tasks():
    today = date.today()
    sample_tasks = [
        (
            "Finish algebra worksheet",
            "Maths",
            "Complete questions 1 through 15.",
            (today - timedelta(days=2)).isoformat(),
            "High",
        ),
        (
            "Review the water cycle",
            "Science",
            "Read the class notes and make a short summary.",
            (today + timedelta(days=1)).isoformat(),
            "Medium",
        ),
        (
            "Prepare history timeline",
            "Social Science",
            "Add the key events from this week's lesson.",
            (today - timedelta(days=1)).isoformat(),
            "Low",
        ),
        (
            "Read assigned chapter",
            "English",
            "Read chapter four and note unfamiliar words.",
            (today + timedelta(days=3)).isoformat(),
            "Medium",
        ),
        (
            "Practice Python loops",
            "Computer",
            "Write a few examples using for and while loops.",
            (today + timedelta(days=5)).isoformat(),
            "High",
        ),
    ]

    connection = get_db_connection()
    try:
        task_count = connection.execute(
            "SELECT COUNT(*) AS count FROM tasks"
        ).fetchone()["count"]
        if task_count == 0:
            connection.executemany(
                """
                INSERT INTO tasks (title, subject, description, due_date, priority)
                VALUES (?, ?, ?, ?, ?)
                """,
                sample_tasks,
            )
            connection.commit()
    finally:
        connection.close()
