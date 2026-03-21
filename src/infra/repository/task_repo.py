from datetime import datetime
from typing import Iterable
from uuid import UUID

from core.domain.types import Complexity, Estimation, Task
from core.ports.task_repository import TaskRepository
from infra.db import db
from infra.util import _dt


class SqliteTaskRepository(TaskRepository):
    def create_task(self, task: Task) -> UUID:
        with db() as conn:
            conn.execute(
                """
                INSERT INTO tasks (
                    id, title,
                    estimation_duration,
                    estimation_confidence,
                    estimation_focus,
                    estimation_complexity,
                    start, end
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(task.id),
                    task.title,
                    task.estimation.duration,
                    task.estimation.confidence,
                    task.estimation.focus,
                    task.estimation.complexity.value,
                    task.start.isoformat(),
                    task.end.isoformat() if task.end else None,
                ),
            )
        return task.id

    def get_task(self, task_id: UUID) -> Task:
        with db() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (str(task_id),),
            ).fetchone()

        if row is None:
            raise KeyError(f"Task {task_id} not found")

        estimation = Estimation(
            duration=row["estimation_duration"],
            confidence=row["estimation_confidence"],
            focus=row["estimation_focus"],
            complexity=Complexity(row["estimation_complexity"]),
        )

        return Task(
            id=UUID(row["id"]),
            title=row["title"],
            estimation=estimation,
            start=datetime.fromisoformat(row["start"]),
            end=_dt(row["end"]),
        )

    def update_task(self, task_id: UUID, task: Task) -> None:
        with db() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET title = ?, end = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.end.isoformat() if task.end else None,
                    str(task_id),
                ),
            )

    def get_task_list(self) -> Iterable[Task]:
        with db() as conn:
            rows = conn.execute("SELECT * FROM tasks").fetchall()

        return [
            Task(
                id=UUID(row["id"]),
                title=row["title"],
                estimation=Estimation(
                    duration=row["estimation_duration"],
                    confidence=row["estimation_confidence"],
                    focus=row["estimation_focus"],
                    complexity=Complexity(row["estimation_complexity"]),
                ),
                start=datetime.fromisoformat(row["start"]),
                end=_dt(row["end"]),
            )
            for row in rows
        ]
