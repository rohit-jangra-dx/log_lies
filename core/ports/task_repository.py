from abc import ABC, abstractmethod
from typing import Any, Optional


class TaskRepository(ABC):
    @abstractmethod
    def create_task(self, task: dict[str, Any]) -> Optional[str]:
        pass

    def get_task(self, task_id: str):
        pass

    def update_task(self, task_id: str):
        pass

    def get_task_list(self):
        pass
