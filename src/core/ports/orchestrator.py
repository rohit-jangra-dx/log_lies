"""
Contains orchestrator ABC used by cli to talk to domain
"""

from abc import ABC, abstractmethod
from typing import Iterable
from uuid import UUID
from datetime import datetime

from core.types import Complexity, Insight, Task


class AppOrchestrator(ABC):
    """
    What it's supposed to do,
    create task
            - while keeping context in mind
            - while doing other stuff too
    create interruptions
    create contexts (internally ofcourse)
    create reflections
    generate insights

    For above tasks, it must rely on all the domain classes
    so this is the gateway through which I/O details talks to the
    domain
    """

    @abstractmethod
    def create_task(
        self,
        title: str,
        estimation_duration: int,
        confidence: int,
        focus: int,
        complexity: Complexity,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def complete_task(self) -> UUID | None:
        raise NotImplementedError

    @abstractmethod
    def list_tasks(self) -> Iterable[Task]:
        raise NotImplementedError

    @abstractmethod
    def create_interruption(self, title) -> None:
        raise NotImplementedError

    @abstractmethod
    def stop_interruption(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def write_reflection(
        self, task_id: UUID, focus: int, complexity: Complexity
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def generate_insight(self, task_id: UUID) -> Insight | None:
        raise NotImplementedError

    @abstractmethod
    def generate_insights_by_range(
        self, start: datetime, end: datetime
    ) -> list[Insight]:
        raise NotImplementedError
