from uuid import UUID, uuid4

import pytest
from core.domain.reflector import Reflector
from core.domain.types import Complexity


def test_create_reflection_returns_reflection_id(reflection_repo):
    reflector = Reflector(reflection_repo)

    r_id = reflector.add_reflection(
        focus=3, task_id=uuid4(), complexity=Complexity.NORMAL
    )

    assert isinstance(r_id, UUID)


def test_create_reflection_with_invalid_args_raises_error(reflection_repo):
    reflector = Reflector(reflection_repo)

    with pytest.raises(ValueError):
        reflector.add_reflection(
            focus=13, task_id=uuid4(), complexity=Complexity.NORMAL
        )
