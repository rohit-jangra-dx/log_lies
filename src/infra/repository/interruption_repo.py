from datetime import datetime
from typing import Iterable
from uuid import UUID

from core.domain.types import Interruption
from core.ports.interruption_repository import InterruptionRepository
from infra.db import db
from infra.util import _dt


class SqliteInterruptionRepository(InterruptionRepository):
    def create_interruption(self, interruption: Interruption) -> UUID:
        with db() as conn:
            conn.execute(
                """
                INSERT INTO interruptions (
                    id,
                    task_id,
                    title,
                    start,
                    end
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(interruption.id),
                    str(interruption.task_id),
                    interruption.title,
                    interruption.start.isoformat(),
                    interruption.end.isoformat() if interruption.end else None,
                ),
            )
        return interruption.id

    def get_interruption(self, interruption_id: UUID) -> Interruption:
        with db() as conn:
            row = conn.execute(
                "SELECT * FROM interruptions WHERE id = ?",
                (str(interruption_id),),
            ).fetchone()

        if row is None:
            raise KeyError(f"Interruption {interruption_id} not found")

        return Interruption(
            id=UUID(row["id"]),
            task_id=UUID(row["task_id"]),
            title=row["title"],
            start=datetime.fromisoformat(row["start"]),
            end=_dt(row["end"]),
        )

    def get_last_interruption(self) -> Interruption | None:
        with db() as conn:
            row = conn.execute(
                """
                SELECT * FROM interruptions
                WHERE end IS NULL
                ORDER BY start DESC
                LIMIT 1
                """,
            ).fetchone()
        if row is None:
            return None
        return Interruption(
            id=UUID(row["id"]),
            task_id=UUID(row["task_id"]),
            title=row["title"],
            start=datetime.fromisoformat(row["start"]),
            end=_dt(row["end"]),
        )

    def update_interruption(
        self, interruption_id: UUID, interruption: Interruption
    ) -> None:
        with db() as conn:
            conn.execute(
                """
                UPDATE interruptions
                SET
                    title = ?,
                    start = ?,
                    end = ?
                WHERE id = ?
                """,
                (
                    interruption.title,
                    interruption.start.isoformat(),
                    interruption.end.isoformat() if interruption.end else None,
                    str(interruption_id),
                ),
            )

    def list_interruptions(self) -> Iterable[Interruption]:
        with db() as conn:
            rows = conn.execute("SELECT * FROM interruptions").fetchall()

        interruptions: list[Interruption] = []
        for row in rows:
            interruptions.append(
                Interruption(
                    id=UUID(row["id"]),
                    task_id=UUID(row["task_id"]),
                    title=row["title"],
                    start=datetime.fromisoformat(row["start"]),
                    end=_dt(row["end"]),
                )
            )
        return interruptions
