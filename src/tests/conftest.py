from typing import Iterable
import uuid
import pytest

from core.domain import reflector
from core.ports.interruption_repository import InterruptionRepository
from core.ports.reflection_repository import ReflectionRepository
from core.ports.task_repository import TaskRepository
from core.domain.types import Interruption, Reflection, Task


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


@pytest.fixture
def interruption_repo():
    """returns an implementation of Interruptionrepository for tmp storage access"""

    class FakeInterruptionRepo(InterruptionRepository):
        def __init__(self) -> None:
            self._interruption = {}

        def create_interruption(self, interruption: Interruption) -> uuid.UUID:
            self._interruption[interruption.id] = interruption
            return interruption.id

        def get_interruption(self, interruption_id: uuid.UUID) -> Interruption:
            return self._interruption[interruption_id]

        def update_interruption(
            self, interruption_id: uuid.UUID, interruption: Interruption
        ) -> None:
            self._interruption[interruption_id] = interruption

        def list_interruptions(self) -> Iterable[Interruption]:
            return self._interruption.values()

    return FakeInterruptionRepo()


@pytest.fixture
def reflection_repo():
    """returns an implementation of Reflectionrepository for tmp storage access"""

    class FakeReflectionRepository(ReflectionRepository):
        def __init__(self) -> None:
            self._reflection = {}

        def create_reflection(self, reflection: Reflection) -> uuid.UUID:
            self._reflection[reflection.id] = reflection
            return reflection.id

        def get_reflection(self, reflection_id: uuid.UUID) -> Reflection:
            return self._reflection[reflection_id]

        def list_reflection(self) -> Iterable[Reflection]:
            return self._reflection.values()

    return FakeReflectionRepository()
