from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from core.domain.inferencer import Inferencer
from core.domain.types import (
    Complexity,
    ContextSwitch,
    Estimation,
    Interruption,
    Reflection,
    Task,
)


def _dt(hours: int) -> datetime:
    """Helper to build deterministic datetimes."""
    base = datetime(2024, 1, 1, 9, 0, tzinfo=timezone.utc)
    return base + timedelta(hours=hours)


def test_get_insight_by_task_computes_basic_metrics(
    task_repo, interruption_repo, reflection_repo, context_repo
):
    # Planned 2h, actually took 3h
    estimation = Estimation(
        duration=2, confidence=7, focus=5, complexity=Complexity.NORMAL
    )
    task = Task(
        title="estimate vs actual",
        estimation=estimation,
        start=_dt(0),
        end=_dt(3),
    )
    task_repo.create_task(task)

    # One 30-minute interruption
    intr = Interruption(
        title="ping",
        task_id=task.id,
        start=_dt(1),
        end=_dt(1) + timedelta(minutes=30),
    )
    interruption_repo.create_interruption(intr)

    # Two reflections
    r1 = Reflection.create(focus=4, task_id=task.id, complexity=Complexity.HARD)
    r2 = Reflection.create(focus=6, task_id=task.id, complexity=Complexity.HARD)
    reflection_repo.create_reflection(r1)
    reflection_repo.create_reflection(r2)

    # Context switches
    other_task_id = uuid4()
    ctx1 = ContextSwitch.create(from_=other_task_id, to_=task.id)
    ctx1.end = ctx1.start + timedelta(minutes=10)
    ctx2 = ContextSwitch.create(from_=task.id, to_=other_task_id)
    ctx2.end = ctx2.start + timedelta(minutes=5)
    context_repo.create(ctx1)
    context_repo.create(ctx2)

    inferencer = Inferencer(task_repo, interruption_repo, reflection_repo, context_repo)

    insight = inferencer.get_insight_by_task(task.id)
    assert insight is not None

    # ---- Duration insight ----
    duration = insight.task_duration_insight
    assert duration.planned_minutes == 120
    assert duration.actual_minutes == 180
    assert duration.error_minutes == 60
    assert duration.abs_error_minutes == 60
    assert pytest.approx(duration.error_ratio, rel=1e-3) == 1.5

    # ---- Interruption insight ----
    interruption = insight.task_interruption_insight
    assert interruption.interruption_count == 1
    assert interruption.interruption_total_minutes == 30
    assert pytest.approx(interruption.interruption_ratio, rel=1e-3) == 30 / 180

    # ---- Calibration insight ----
    calibration = insight.task_calibration_insight
    assert calibration.reflection_count == 2
    assert pytest.approx(calibration.average_reflected_focus, rel=1e-3) == 5.0
    assert calibration.reflected_complexity == Complexity.HARD
    assert calibration.difficulty_match is False

    # ---- Context switch insight ----
    context = insight.task_context_switch_insight
    assert context.context_switches_in == 1
    assert context.context_switches_out == 1
    assert pytest.approx(context.context_switch_rate_per_hour, rel=1e-3) == 2 / 3


def test_get_insight_by_task_returns_none_for_open_task(
    task_repo, interruption_repo, reflection_repo, context_repo
):
    estimation = Estimation(
        duration=1, confidence=5, focus=5, complexity=Complexity.NORMAL
    )
    task = Task(
        title="still running",
        estimation=estimation,
        start=_dt(0),
        end=None,
    )
    task_repo.create_task(task)

    inferencer = Inferencer(task_repo, interruption_repo, reflection_repo, context_repo)

    insight = inferencer.get_insight_by_task(task.id)
    assert insight is None


def test_get_insight_by_time_line_filters_tasks(
    task_repo, interruption_repo, reflection_repo, context_repo
):
    estimation = Estimation(
        duration=1, confidence=5, focus=5, complexity=Complexity.NORMAL
    )

    t1 = Task(title="inside", estimation=estimation, start=_dt(0), end=_dt(1))
    t2 = Task(title="before", estimation=estimation, start=_dt(-5), end=_dt(-4))
    t3 = Task(title="overlap", estimation=estimation, start=_dt(2), end=_dt(4))

    for t in (t1, t2, t3):
        task_repo.create_task(t)

    inferencer = Inferencer(task_repo, interruption_repo, reflection_repo, context_repo)

    window_start = _dt(0)
    window_end = _dt(3)

    insights = inferencer.get_insight_by_time_line(window_start, window_end)
    titles = {ins.title for ins in insights}

    assert "inside" in titles
    assert "overlap" in titles
    assert "before" not in titles
