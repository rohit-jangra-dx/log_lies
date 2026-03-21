from typing import Iterable
import uuid

import pytest
from faker import Faker

from core.ports import (
    ContextSwitchRepository,
    InterruptionRepository,
    ReflectionRepository,
    TaskRepository,
)
from core.types import (
    Complexity,
    ContextSwitch,
    Estimation,
    Interruption,
    Reflection,
    Task,
)

faker = Faker()


@pytest.fixture
def task_factory():
    """Factory for creating fake tasks"""

    def _create_task():
        return Task(
            title=faker.sentence(nb_words=3),
            estimation=Estimation(
                duration=faker.random_int(min=1),
                confidence=faker.random_int(min=1, max=10),
                focus=faker.random_int(min=10, max=10),
                complexity=faker.random_element(
                    [
                        Complexity.EASY,
                        Complexity.NORMAL,
                        Complexity.HARD,
                        Complexity.NEW,
                    ]
                ),
            ),
        )

    return _create_task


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

        def get_last_interruption(self) -> Interruption | None:
            if not self._interruption:
                return None

            return next(reversed(self._interruption.values()))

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


@pytest.fixture
def context_repo():
    """returns an implementatin of ContextSwitchRepository for tmp storage access"""

    class FakeContextSwitchRepository(ContextSwitchRepository):
        def __init__(self) -> None:
            self._contexts = {}

        def create(self, context_switch: ContextSwitch) -> uuid.UUID:
            self._contexts[context_switch.id] = context_switch
            return context_switch.id

        def update(self, c_id: uuid.UUID, context_switch: ContextSwitch) -> None:
            self._contexts[c_id] = context_switch

        def get_by_id(self, c_id: uuid.UUID) -> ContextSwitch:
            return self._contexts[c_id]

        def list(self) -> Iterable[ContextSwitch]:
            return self._contexts.values()

        def get_by_open(self) -> Iterable[ContextSwitch]:
            return (ctx for ctx in self._contexts.values() if ctx.end is None)

    return FakeContextSwitchRepository()
