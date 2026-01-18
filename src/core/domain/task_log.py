import datetime
import uuid
from core.domain.types import Complexity, Task
from core.ports.task_repository import TaskRepository


class TaskLog:
    def __init__(self, repo: TaskRepository) -> None:
        self.repo = repo

    def add_task(
        self,
        title: str,
        estimation_duration: int,
        confidence: int,
        focus: int,
        complexity: Complexity = Complexity.NORMAL,
    ) -> uuid.UUID:
        """Creates Tasks!, later add execption handeling and stuff too"""
        task = Task.create(
            title=title,
            estimation_duration=estimation_duration,
            confidence=confidence,
            focus=focus,
            complexity=complexity,
        )

        return self.repo.create_task(task)

    def update_task(self, task_id: uuid.UUID, completed_at: datetime.datetime) -> None:
        """udpates the task"""
        task = self.repo.get_task(task_id=task_id)
        task.complete(completed_at=completed_at)

        self.repo.update_task(task_id, task)
