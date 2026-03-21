from datetime import datetime
from typing import Iterable
from uuid import UUID

from core.types import ContextSwitch
from core.ports import ContextSwitchRepository
from infra.db import db
from infra.util import _dt


class SqliteContextSwitchRepository(ContextSwitchRepository):
    def create(self, context_switch: ContextSwitch) -> UUID:
        with db() as conn:
            conn.execute(
                """
                INSERT INTO context_switches (
                    id,
                    from_task_id,
                    to_task_id,
                    start,
                    end
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(context_switch.id),
                    str(context_switch.from_) if context_switch.from_ else None,
                    str(context_switch.to_),
                    context_switch.start.isoformat(),
                    context_switch.end.isoformat() if context_switch.end else None,
                ),
            )
        return context_switch.id

    def update(self, c_id: UUID, context_switch: ContextSwitch) -> None:
        with db() as conn:
            conn.execute(
                """
                UPDATE context_switches
                SET
                    from_task_id = ?,
                    to_task_id = ?,
                    start = ?,
                    end = ?
                WHERE id = ?
                """,
                (
                    str(context_switch.from_) if context_switch.from_ else None,
                    str(context_switch.to_),
                    context_switch.start.isoformat(),
                    context_switch.end.isoformat() if context_switch.end else None,
                    str(c_id),
                ),
            )

    def get_by_id(self, c_id: UUID) -> ContextSwitch:
        with db() as conn:
            row = conn.execute(
                "SELECT * FROM context_switches WHERE id = ?",
                (str(c_id),),
            ).fetchone()

        if row is None:
            raise KeyError(f"ContextSwitch {c_id} not found")

        return ContextSwitch(
            id=UUID(row["id"]),
            from_=UUID(row["from_task_id"]) if row["from_task_id"] else None,
            to_=UUID(row["to_task_id"]),
            start=datetime.fromisoformat(row["start"]),
            end=_dt(row["end"]),
        )

    def get_by_open(self) -> Iterable[ContextSwitch]:
        with db() as conn:
            rows = conn.execute(
                "SELECT * FROM context_switches WHERE end IS NULL",
            ).fetchall()

        contexts: list[ContextSwitch] = []
        for row in rows:
            contexts.append(
                ContextSwitch(
                    id=UUID(row["id"]),
                    from_=UUID(row["from_task_id"]) if row["from_task_id"] else None,
                    to_=UUID(row["to_task_id"]),
                    start=datetime.fromisoformat(row["start"]),
                    end=_dt(row["end"]),
                )
            )
        return contexts

    def list(self) -> Iterable[ContextSwitch]:
        with db() as conn:
            rows = conn.execute("SELECT * FROM context_switches").fetchall()

        contexts: list[ContextSwitch] = []
        for row in rows:
            contexts.append(
                ContextSwitch(
                    id=UUID(row["id"]),
                    from_=UUID(row["from_task_id"]) if row["from_task_id"] else None,
                    to_=UUID(row["to_task_id"]),
                    start=datetime.fromisoformat(row["start"]),
                    end=_dt(row["end"]),
                )
            )
        return contexts
