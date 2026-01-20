from uuid import UUID
from core.config.logger import get_logger
from core.domain.types import Complexity, Reflection
from core.ports.reflection_repository import ReflectionRepository

log = get_logger(__name__)


class Reflector:
    def __init__(self, repo: ReflectionRepository) -> None:
        self.repo = repo

    def add_reflection(self, focus: int, task_id: UUID, complexity: Complexity) -> UUID:
        reflection = Reflection.create(
            focus=focus, task_id=task_id, complexity=complexity
        )

        log.info("reflection added", extra={"payload": reflection})
        self.repo.create_reflection(reflection=reflection)
        return reflection.id
