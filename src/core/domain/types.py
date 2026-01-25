from datetime import datetime, timezone
from enum import Enum
import uuid
from dataclasses import dataclass, field


# -------------- utils
def utc_now():
    return datetime.now(tz=timezone.utc)


# -------------- Task ---------------


class Complexity(Enum):
    NEW = "New"
    HARD = "Hard"
    EASY = "Easy"
    NORMAL = "Normal"


@dataclass(frozen=True, slots=True)
class Estimation:
    duration: int  # In hours
    confidence: int
    focus: int
    complexity: Complexity = Complexity.NORMAL

    def __post_init__(self):
        if self.duration <= 0:
            raise ValueError("duration must be > 0")
        if not (1 <= self.confidence <= 10):
            raise ValueError("confidence must be between 1 and 10")
        if not (1 <= self.focus <= 10):
            raise ValueError("confidence must be between 1 and 10")


@dataclass(slots=True)
class Task:
    title: str
    estimation: Estimation
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    start: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    end: datetime | None = None

    def __post_init__(self):
        if self.end and self.end < self.start:
            raise ValueError("end cannot be before start")

    @staticmethod
    def create(
        title: str,
        estimation_duration: int,
        confidence: int,
        focus: int,
        complexity: Complexity,
    ) -> "Task":
        if not title:
            raise ValueError("Title required")

        estimation = Estimation(
            duration=estimation_duration,
            confidence=confidence,
            focus=focus,
            complexity=complexity,
        )

        return Task(title=title, estimation=estimation)

    def complete(self) -> None:
        if self.end is not None:
            raise ValueError("Task already completed")

        self.end = utc_now()


# ---------------- Interruption -------------


@dataclass(slots=True)
class Interruption:
    title: str
    task_id: uuid.UUID
    start: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    end: datetime | None = None
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    def __post_init__(self):
        if not isinstance(self.task_id, uuid.UUID):
            raise TypeError("task_id must be a UUID")

        if self.end and self.end < self.start:
            raise ValueError("end cannot be before start")

    @staticmethod
    def create(title: str, task_id: uuid.UUID) -> "Interruption":
        if not title:
            raise ValueError("Title required")

        return Interruption(title=title, task_id=task_id)

    def stop(self):
        if self.end is not None:
            raise ValueError("Interruption is already stopped")

        self.end = utc_now()


# --------------- Reflection -----------------


@dataclass(slots=True)
class Reflection:
    focus: int
    task_id: uuid.UUID
    complexity: Complexity = Complexity.NORMAL
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    def __post_init__(self):
        if not isinstance(self.task_id, uuid.UUID):
            raise TypeError("task_id must be a UUID")

        if not (1 <= self.focus <= 10):
            raise ValueError("focus must be between 1 and 10")

    @staticmethod
    def create(focus: int, task_id: uuid.UUID, complexity: Complexity) -> "Reflection":
        return Reflection(focus=focus, task_id=task_id, complexity=complexity)


# --------------- Context Switch --------------


@dataclass(slots=True)
class ContextSwitch:
    from_: uuid.UUID
    to_: uuid.UUID
    start: datetime = field(default_factory=utc_now)
    end: datetime | None = None
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    def __post_init__(self):
        if self.end and self.end < self.start:
            raise ValueError("end cannot be before start")

    @staticmethod
    def create(from_: uuid.UUID, to_: uuid.UUID) -> "ContextSwitch":
        return ContextSwitch(from_=from_, to_=to_)

    def close(self):
        if self.end is not None:
            raise ValueError("Context already closed")

        self.end = utc_now()
