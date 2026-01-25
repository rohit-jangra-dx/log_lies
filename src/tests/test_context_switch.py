"""
what it tests -
context switch records are created with correct information
they are closing correctly
and which task is currently in context by reading it's magic
"""

from dataclasses import dataclass
import pytest
from uuid import UUID
from core.domain.context_switcher import ContextSwitcher
from core.ports.context_switch_repository import ContextSwitchRepository


@dataclass
class ContextSetup:
    task1_id: UUID
    task2_id: UUID
    context_id: UUID
    switcher: ContextSwitcher
    context_repo: ContextSwitchRepository


@pytest.fixture
def setup_context(task_repo, task_factory, context_repo) -> ContextSetup:
    """Setup a context switch between two tasks"""
    context_switcher = ContextSwitcher(context_repo, task_repo)

    task1_id = task_repo.create_task(task_factory())
    task2_id = task_repo.create_task(task_factory())
    c_id = context_switcher.create_context(task1_id, task2_id)

    return ContextSetup(
        task1_id=task1_id,
        task2_id=task2_id,
        context_id=c_id,
        switcher=context_switcher,
        context_repo=context_repo,
    )


def test_create_context_switch_successfully(setup_context):
    assert isinstance(setup_context.context_id, UUID)


def test_closing_context_successfully(setup_context):
    setup_context.switcher.update_context(setup_context.context_id)

    context = setup_context.context_repo.get_by_id(setup_context.context_id)
    assert context.end is not None


def test_get_recent_task(setup_context):
    task_id = setup_context.switcher.get_recent_task()
    assert task_id == setup_context.task2_id


def test_get_recent_task_when_no_open_contexts(context_repo, task_repo):
    switcher = ContextSwitcher(context_repo, task_repo)
    assert switcher.get_recent_task() is None


def test_get_active_task_returns_open_incomplete_task(setup_context):
    task_id = setup_context.switcher.resolve_active_task()
    assert task_id == setup_context.task2_id


def test_get_active_task_closes_context_if_task_completed(setup_context, task_repo):
    task = task_repo.get_task(setup_context.task2_id)
    task.complete()
    task_repo.update_task(task.id, task)

    active = setup_context.switcher.resolve_active_task()

    assert active is None

    ctx = setup_context.context_repo.get_by_id(setup_context.context_id)
    assert ctx.end is not None


def test_get_active_task_falls_back_to_previous_context(
    context_repo, task_repo, task_factory
):
    switcher = ContextSwitcher(context_repo, task_repo)

    t1 = task_repo.create_task(task_factory())
    t2 = task_repo.create_task(task_factory())
    t3 = task_repo.create_task(task_factory())

    c1 = switcher.create_context(t1, t2)
    c2 = switcher.create_context(t2, t3)

    task = task_repo.get_task(t3)
    task.complete()
    task_repo.update_task(task.id, task)

    active = switcher.resolve_active_task()
    assert active == t2
