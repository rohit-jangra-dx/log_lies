from .db import db


def init_db():
    with db() as conn:
        cursor = conn.cursor()

        # ---------------- Tasks ----------------
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,

            -- Estimation
            estimation_duration INTEGER NOT NULL,
            estimation_confidence INTEGER NOT NULL,
            estimation_focus INTEGER NOT NULL,
            estimation_complexity TEXT NOT NULL,

            start TEXT NOT NULL,
            end TEXT
        )
        """
        )

        # ---------------- Interruptions ----------------
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS interruptions (
            id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            title TEXT NOT NULL,
            start TEXT NOT NULL,
            end TEXT,

            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )
        """
        )

        # ---------------- Reflections ----------------
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS reflections (
            id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            focus INTEGER NOT NULL,
            complexity TEXT NOT NULL,
            created_at TEXT NOT NULL,

            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )
        """
        )

        # ---------------- Context Switches ----------------
        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS context_switches (
            id TEXT PRIMARY KEY,
            from_task_id TEXT NOT NULL,
            to_task_id TEXT NOT NULL,
            start TEXT NOT NULL,
            end TEXT,

            FOREIGN KEY (from_task_id) REFERENCES tasks(id),
            FOREIGN KEY (to_task_id) REFERENCES tasks(id)
        )
        """
        )
