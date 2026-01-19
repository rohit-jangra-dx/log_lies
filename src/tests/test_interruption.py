from uuid import UUID, uuid4

import pytest
from core.domain.interruptor import Interruptor
from core.domain.types import Interruption


def test_create_interruption_returns_id(interruption_repo):
    interruptor = Interruptor(interruption_repo)

    i_id = interruptor.add_interruption(title="fake_interruption", task_id=uuid4())
    assert isinstance(i_id, UUID)


def test_stop_interruption_successfully(interruption_repo):
    interruptor = Interruptor(interruption_repo)

    i_id = interruptor.add_interruption(title="fake_interruption", task_id=uuid4())

    interruptor.update_interruption(i_id)

    obj = interruption_repo.get_interruption(i_id)

    assert isinstance(obj, Interruption) and not obj.end == None


def test_update_nonexistent_task_raises(interruption_repo):
    log = Interruptor(interruption_repo)

    with pytest.raises(KeyError):
        log.update_interruption(UUID(int=0))


def test_stop_interruption_twice_is_rejected(interruption_repo):
    interruptor = Interruptor(interruption_repo)

    i_id = interruptor.add_interruption(title="fake_interruption", task_id=uuid4())

    interruptor.update_interruption(i_id)

    with pytest.raises(ValueError):
        interruptor.update_interruption(i_id)
