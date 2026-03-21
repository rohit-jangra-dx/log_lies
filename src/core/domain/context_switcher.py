"""
This module handles the track on which task is currently active. It stores
context switches in tasks.
How it calculates the current task?
- It fetches up the latest context-swtich which not closed.
- It checks on the to - task if it's complete
"""


from uuid import UUID
from core.domain.types import ContextSwitch
from core.ports.context_switch_repository import ContextSwitchRepository
from core.ports.task_repository import TaskRepository


class ContextSwitcher:
    def __init__(
        self, context_repo: ContextSwitchRepository, task_repo: TaskRepository
    ) -> None:
        self.c_repo = context_repo
        self.t_repo = task_repo

    def create_context(self, from_: UUID, to_: UUID) -> UUID:
        context_switch = ContextSwitch(from_, to_)
        return self.c_repo.create(context_switch)

    def update_context(self, context_id: UUID) -> None:
        context = self.c_repo.get_by_id(context_id)

        context.close()

        self.c_repo.update(context_id, context)

    def get_recent_task(self) -> UUID | None:
        """Dumb and simple, returns task from last open context"""
        open_contexts = list(self.c_repo.get_by_open())

        if not open_contexts:
            return None

        latest_context = max(open_contexts, key=lambda ctx: ctx.start)

        return latest_context.to_

    def resolve_active_task(self) -> UUID | None:
        """
        It grabs all open contexts, checks every
        task it was opened on (ctx.to) for completeness.
        Closes contexts and move on to find real ative task.
        """
        open_contexts = sorted(
            self.c_repo.get_by_open(),
            key=lambda ctx: ctx.start,
            reverse=True,
        )

        if not open_contexts:
            return None

        for ctx in open_contexts:
            task = self.t_repo.get_task(ctx.to_)

            # FIXME: this condition is exposing task to context manager directly
            if task.end is not None:
                ctx.close()
                self.c_repo.update(ctx.id, ctx)
                continue

            return ctx.to_

        return None
