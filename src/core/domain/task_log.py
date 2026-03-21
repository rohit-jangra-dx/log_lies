from typing import Iterable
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

    def update_task(self, task_id: uuid.UUID) -> None:
        """udpates the task"""
        task = self.repo.get_task(task_id=task_id)
        task.complete()

        self.repo.update_task(task_id, task)

    def list_tasks(self) -> Iterable[Task]:
        return self.repo.get_task_list()
