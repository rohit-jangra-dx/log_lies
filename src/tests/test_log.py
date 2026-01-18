from datetime import datetime, timezone
from uuid import UUID
import pytest

from core.domain.task_log import TaskLog
from core.domain.types import Estimation, Task


def test_create_task_persists_task(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fkae task", estimation_duration=1, confidence=5, focus=4
    )

    assert isinstance(task_id, UUID)


def test_update_task_updates_complete_time(task_repo):
    log = TaskLog(task_repo)

    task_id = log.add_task(
        title="fkae task", estimation_duration=1, confidence=5, focus=4
    )

    completed_at = datetime.now(timezone.utc)
    log.update_task(task_id, completed_at)

    task = task_repo.get_task(task_id)

    assert task.end == completed_at
