from datetime import datetime
from typing import Iterable
from uuid import UUID

from core.domain.types import Complexity, Reflection
from core.ports.reflection_repository import ReflectionRepository
from infra.db import db
from infra.util import _dt


class SqliteReflectionRepository(ReflectionRepository):
    def create_reflection(self, reflection: Reflection) -> UUID:
        with db() as conn:
            conn.execute(
                """
                INSERT INTO reflections (
                    id,
                    task_id,
                    focus,
                    complexity,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(reflection.id),
                    str(reflection.task_id),
                    reflection.focus,
                    reflection.complexity.value,
                    reflection.created_at.isoformat(),
                ),
            )
        return reflection.id

    def get_reflection(self, reflection_id: UUID) -> Reflection:
        with db() as conn:
            row = conn.execute(
                "SELECT * FROM reflections WHERE id = ?",
                (str(reflection_id),),
            ).fetchone()

        if row is None:
            raise KeyError(f"Reflection {reflection_id} not found")

        return Reflection(
            id=UUID(row["id"]),
            task_id=UUID(row["task_id"]),
            focus=row["focus"],
            complexity=Complexity(row["complexity"]),
            created_at=_dt(row["created_at"]) or datetime.now(),
        )

    def list_reflection(self) -> Iterable[Reflection]:
        with db() as conn:
            rows = conn.execute("SELECT * FROM reflections").fetchall()

        reflections: list[Reflection] = []
        for row in rows:
            reflections.append(
                Reflection(
                    id=UUID(row["id"]),
                    task_id=UUID(row["task_id"]),
                    focus=row["focus"],
                    complexity=Complexity(row["complexity"]),
                    created_at=_dt(row["created_at"]) or datetime.now(),
                )
            )
        return reflections

