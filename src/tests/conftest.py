from typing import Iterable
import uuid
import pytest

from core.ports.task_repository import TaskRepository
from core.domain.types import Task


@pytest.fixture
def task_repo():
    """returns an implementation of Taskrepository for tmp storage access"""

    class FakeTaskRepo(TaskRepository):
        def __init__(self) -> None:
            self._tasks = {}

        def create_task(self, task: Task) -> uuid.UUID:
            self._tasks[task.id] = task
            return task.id

        def update_task(self, task_id: uuid.UUID, task: Task) -> None:
            self._tasks[task_id] = task

        def get_task(self, task_id: uuid.UUID) -> Task:
            return self._tasks[task_id]

        def get_task_list(self) -> Iterable[Task]:
            return self._tasks.values()

    return FakeTaskRepo()
