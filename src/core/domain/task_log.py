import uuid
from core.domain.types import Complexity, Task
from core.ports.task_repository import TaskRepository
from core.config.logger import get_logger


log = get_logger(__name__)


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

        log.info("task created", extra={"payload": task})
        return self.repo.create_task(task)

    def update_task(self, task_id: uuid.UUID) -> None:
        """udpates the task"""
        task = self.repo.get_task(task_id=task_id)
        task.complete()

        log.info("task updated", extra={"payload": task})
        self.repo.update_task(task_id, task)
