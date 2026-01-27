from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from core.domain.types import (
    Insight,
    TaskDurationInsight,
    TaskCalibrationInsight,
    TaskInterruptionInsight,
    TaskContextSwitchInsight,
    Task,
    Interruption,
    Reflection,
    ContextSwitch,
    utc_now,
)
from core.ports import task_repository
from core.ports.context_switch_repository import ContextSwitchRepository
from core.ports.interruption_repository import InterruptionRepository
from core.ports.reflection_repository import ReflectionRepository
from core.ports.task_repository import TaskRepository


class Inferencer:
    """Domain service that derives Insights from stored events.

    It has a read-only boundary: it only depends on repositories and
    returns immutable Insight value objects.
    """

    def __init__(
        self,
        task_repo: TaskRepository,
        interruption_repo: InterruptionRepository,
        reflection_repo: ReflectionRepository,
        context_repo: ContextSwitchRepository,
    ) -> None:
        self._task_repo = task_repo
        self._interruption_repo = interruption_repo
        self._reflection_repo = reflection_repo
        self._context_repo = context_repo

    # --------------- Public API -----------------
    def get_insight_by_task(self, task_id: UUID) -> Insight | None:
        """Build an Insight for a single task."""
        task = self._task_repo.get_task(task_id)
        # return early if task still open
        if task.end is None:
            return None

        interruptions = [
            i
            for i in self._interruption_repo.list_interruptions()
            if i.task_id == task_id
        ]
        reflections = [
            r for r in self._reflection_repo.list_reflection() if r.task_id == task_id
        ]
        contexts = list(self._context_repo.list())

        return self._build_insight(task, interruptions, reflections, contexts)

    def get_insight_by_time_line(self, start: datetime, end: datetime) -> list[Insight]:
        """Return Insights for tasks whose lifetime intersects [start, end].

        This keeps the boundary simple by working at the domain level.
        """
        if start > end:
            raise ValueError("start must be before or equal to end")

        tasks = list(self._task_repo.get_task_list())

        def _overlaps_window(t: Task) -> bool:
            t_start = t.start
            t_end = t.end or end
            return not (t_end < start or t_start > end)

        window_tasks = [t for t in tasks if _overlaps_window(t)]

        # Fetch once, then share across tasks
        interruptions = list(self._interruption_repo.list_interruptions())
        reflections = list(self._reflection_repo.list_reflection())
        contexts = list(self._context_repo.list())

        insights: list[Insight] = []
        for task in window_tasks:
            t_interruptions = [i for i in interruptions if i.task_id == task.id]
            t_reflections = [r for r in reflections if r.task_id == task.id]
            insight = self._build_insight(
                task, t_interruptions, t_reflections, contexts
            )
            insights.append(insight)

        return insights

    # --------------- Internal helpers -----------------
    def _build_insight(
        self,
        task: Task,
        interruptions: list[Interruption],
        reflections: list[Reflection],
        contexts: list[ContextSwitch],
    ) -> Insight:
        planned_minutes = task.estimation.duration * 60

        # Actual duration and basic error metrics
        task_duration_insight = self._get_task_duration_insight(task)

        # Reflections: difficulty & focus
        task_calibration_insight = self._get_task_calibration_insight(task, reflections)

        # Interruptions
        task_interruption_insight = self._get_task_interruption_insight(
            actual_minutes=task_duration_insight.actual_minutes,
            interruptions=interruptions,
        )

        # Context switches
        task_context_switch_insight = self._get_task_context_switch_insight(
            task_id=task.id,
            actual_minutes=task_duration_insight.actual_minutes,
            contexts=contexts,
        )

        return Insight(
            task_id=task.id,
            title=task.title,
            start=task.start,
            end=task.end,
            task_duration_insight=task_duration_insight,
            task_calibration_insight=task_calibration_insight,
            task_interruption_insight=task_interruption_insight,
            task_context_switch_insight=task_context_switch_insight,
        )

    def _get_task_duration_insight(self, task: Task) -> TaskDurationInsight:
        """helper for calculating task time durations"""
        planned_minutes = task.estimation.duration * 60

        if task.end is None:
            actual_minutes = None
            error_minutes = None
            abs_error_minutes = None
            error_ratio = None
        else:
            actual_delta = task.end - task.start
            actual_minutes = int(actual_delta.total_seconds() // 60)
            if (
                actual_minutes <= 0
            ):  # zero-length means start and end are lying (system don't let u pick them or it could happen due to clock precision)
                actual_minutes = 1
            error_minutes = actual_minutes - planned_minutes
            abs_error_minutes = abs(error_minutes)
            error_ratio: float | None = actual_minutes / planned_minutes

        return TaskDurationInsight(
            planned_minutes=planned_minutes,
            actual_minutes=actual_minutes,
            error_minutes=error_minutes,
            abs_error_minutes=abs_error_minutes,
            error_ratio=error_ratio,
        )

    def _get_task_calibration_insight(
        self, task: Task, reflections: list[Reflection]
    ) -> TaskCalibrationInsight:
        """helper to calculate Reflections: difficulity & focus"""
        reflection_count = len(reflections)
        if not reflection_count:
            reflected_complexity = None
            avg_focus = None
            difficulity_match = None
        else:
            latest_reflection = max(reflections, key=lambda r: r.created_at)
            reflected_complexity = latest_reflection.complexity
            # for single task it will be single reflection ALWAYS so useless for single task!
            avg_focus = sum(r.focus for r in reflections) / reflection_count
            difficulity_match = reflected_complexity == task.estimation.complexity

        return TaskCalibrationInsight(
            planned_complexity=task.estimation.complexity,
            reflected_complexity=reflected_complexity,
            difficulty_match=difficulity_match,
            planned_confidence=task.estimation.confidence,
            average_reflected_focus=avg_focus,
            reflection_count=reflection_count,
        )

    def _get_task_interruption_insight(
        self, actual_minutes: int | None, interruptions: list[Interruption]
    ) -> TaskInterruptionInsight:
        """helper to calculate Interruptions during task"""
        interruption_count = len(interruptions)
        interruption_total_minutes = 0
        now = utc_now()
        for intr in interruptions:
            intr_end = intr.end or now
            intr_delta = intr_end - intr.start
            interruption_total_minutes += int(intr_delta.total_seconds() // 60)

        if actual_minutes and actual_minutes > 0:
            interruption_ratio = interruption_total_minutes / actual_minutes
        else:
            interruption_ratio = None

        return TaskInterruptionInsight(
            interruption_count=interruption_count,
            interruption_total_minutes=interruption_total_minutes,
            interruption_ratio=interruption_ratio,
        )

    def _get_task_context_switch_insight(
        self, task_id: UUID, actual_minutes: int | None, contexts: list[ContextSwitch]
    ) -> TaskContextSwitchInsight:
        """helper to calculate context_switches during the task"""
        switches_in = sum(1 for ctx in contexts if ctx.to_ == task_id)
        switches_out = sum(1 for ctx in contexts if ctx.from_ == task_id)
        total_switches = switches_in + switches_out

        if actual_minutes and actual_minutes > 0:
            hours = actual_minutes / 60.0
            context_switch_rate_per_hour = total_switches / hours if hours > 0 else None
        else:
            context_switch_rate_per_hour = None

        return TaskContextSwitchInsight(
            context_switches_in=switches_in,
            context_switches_out=switches_out,
            context_switch_rate_per_hour=context_switch_rate_per_hour,
        )
