import uuid
from abc import ABC, abstractmethod
from typing import Any, Iterable, Optional

from core.domain.types import Task


class TaskRepository(ABC):
    @abstractmethod
    def create_task(self, task: Task) -> uuid.UUID:
        raise NotImplementedError

    def get_task(self, task_id: uuid.UUID) -> Task:
        raise NotImplementedError

    def update_task(self, task_id: uuid.UUID, task: Task) -> None:
        raise NotImplementedError

    def get_task_list(self) -> Iterable[Task]:
        raise NotImplementedError
