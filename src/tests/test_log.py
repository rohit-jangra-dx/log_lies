from datetime import datetime, timezone, timedelta
from uuid import UUID
import pytest

from core.domain.task_log import TaskLog


def test_add_task_returns_task_id(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fake task",
        estimation_duration=1,
        confidence=5,
        focus=4,
    )

    assert isinstance(task_id, UUID)


def test_complete_task_sets_end_time(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fake task",
        estimation_duration=1,
        confidence=5,
        focus=4,
    )

    completed_at = datetime.now(timezone.utc)

    log.update_task(task_id, completed_at)

    task = task_repo.get_task(task_id)
    assert task.end == completed_at


def test_complete_task_rejects_invalid_completion_time(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fake task",
        estimation_duration=1,
        confidence=5,
        focus=4,
    )

    # completion before task start (invalid)
    invalid_completed_at = datetime.now(timezone.utc) - timedelta(days=1)

    with pytest.raises(ValueError):
        log.update_task(task_id, invalid_completed_at)


def test_update_nonexistent_task_raises(task_repo):
    log = TaskLog(task_repo)

    with pytest.raises(KeyError):
        log.update_task(UUID(int=0), datetime.now(timezone.utc))


def test_complete_task_twice_is_rejected(task_repo):
    log = TaskLog(task_repo)
    task_id = log.add_task(
        title="fake task",
        estimation_duration=1,
        confidence=5,
        focus=4,
    )
    completed_at = datetime.now(timezone.utc)
    log.update_task(task_id, completed_at)

    with pytest.raises(ValueError):
        log.update_task(task_id, completed_at)


def test_complete_task_requires_timezone_aware_datetime(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fake task",
        estimation_duration=1,
        confidence=5,
        focus=4,
    )

    with pytest.raises(ValueError):
        log.update_task(task_id, datetime.now())
