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
    duration: int  # In minutes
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
    start: datetime = field(default_factory=utc_now)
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
    start: datetime = field(default_factory=utc_now)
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
    created_at: datetime = field(default_factory=utc_now)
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
    from_: uuid.UUID | None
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


# ----------------Insight----------------------


@dataclass(frozen=True, slots=True)
class TaskDurationInsight:
    # Estimate vs actual
    planned_minutes: int
    actual_minutes: int | None
    error_minutes: int | None
    abs_error_minutes: int | None
    error_ratio: float | None  # actual / planned


@dataclass(frozen=True, slots=True)
class TaskCalibrationInsight:
    # Difficulty & calibration
    planned_complexity: Complexity
    reflected_complexity: Complexity | None
    difficulty_match: bool | None

    planned_confidence: int
    average_reflected_focus: float | None
    reflection_count: int


@dataclass(frozen=True, slots=True)
class TaskInterruptionInsight:
    # Interruptions
    interruption_count: int
    interruption_total_minutes: int
    interruption_ratio: float | None  # interruption time / actual time


@dataclass(frozen=True, slots=True)
class TaskContextSwitchInsight:
    # Context switches
    context_switches_in: int
    context_switches_out: int
    context_switch_rate_per_hour: float | None


@dataclass(frozen=True, slots=True)
class Insight:
    """Diagnostic summary for a single task.

    This is a read-only value object derived from Tasks, Interruptions,
    Reflections and ContextSwitches. It does not get mutated or persisted
    directly; the Inferencer is responsible for constructing it.
    """

    # Identity / scope
    task_id: uuid.UUID
    title: str
    start: datetime
    end: datetime | None

    task_duration_insight: TaskDurationInsight
    task_calibration_insight: TaskCalibrationInsight
    task_interruption_insight: TaskInterruptionInsight
    task_context_switch_insight: TaskContextSwitchInsight
