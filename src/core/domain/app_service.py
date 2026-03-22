from datetime import datetime
from typing import Iterable
from uuid import UUID
from core.types import Complexity, Insight, Task
from core.ports import AppOrchestrator

from .task_log import TaskLog
from .context_switcher import ContextSwitcher
from .interruptor import Interruptor
from .reflector import Reflector
from .inferencer import Inferencer


class AppService(AppOrchestrator):
    def __init__(
        self,
        task_log: TaskLog,
        context_switcher: ContextSwitcher,
        interruptor: Interruptor,
        reflector: Reflector,
        inferencer: Inferencer,
    ) -> None:
        self.task_log = task_log
        self.context_switcher = context_switcher
        self.interruptor = interruptor
        self.reflector = reflector
        self.inferencer = inferencer

    def create_task(
        self,
        title: str,
        estimation_duration: int,
        confidence: int = 5,
        focus: int = 5,
        complexity: Complexity = Complexity.NORMAL,
    ) -> None:
        """
        To create task :-
        First check If there are any Tasks currently open
        or any contexts that you need to bind first then create New Task
        """
        new_task_id = self.task_log.add_task(
            title=title,
            estimation_duration=estimation_duration,
            confidence=confidence,
            focus=focus,
            complexity=complexity,
        )

        # Check if something is already running
        current_task_id = self.context_switcher.resolve_active_task()
        # Switch context: park the old task, point to the new one
        self.context_switcher.create_context(from_=current_task_id, to_=new_task_id)

    def list_tasks(self) -> Iterable[Task]:
        """For now simple list all the task, later add the pagination"""
        return self.task_log.list_tasks()

    def complete_task(self) -> UUID | None:
        """marks the most recent task done"""
        current_task_id = self.context_switcher.resolve_active_task()
        if current_task_id:
            self.task_log.update_task(current_task_id)
            return current_task_id

    def create_interruption(self, title: str) -> None:
        """Logs Interruption in the tasks"""
        current_task_id = self.context_switcher.resolve_active_task()
        if current_task_id:
            self.interruptor.add_interruption(title=title, task_id=current_task_id)
        return None

    def stop_interruption(self) -> None:
        self.interruptor.stop_interruption()

    def write_reflection(
        self, task_id: UUID, focus: int = 5, complexity: Complexity = Complexity.NORMAL
    ) -> None:
        self.reflector.add_reflection(
            focus=focus, task_id=task_id, complexity=complexity
        )

    def generate_insight(self, task_id: UUID) -> Insight | None:
        return self.inferencer.get_insight_by_task(task_id=task_id)

    def generate_insights_by_range(
        self, start: datetime, end: datetime
    ) -> list[Insight]:
        return self.inferencer.get_insight_by_time_line(start=start, end=end)
