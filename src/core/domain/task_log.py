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
