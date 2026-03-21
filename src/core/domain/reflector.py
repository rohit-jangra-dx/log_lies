from uuid import UUID
from core.domain.types import Complexity, Reflection
from core.ports.reflection_repository import ReflectionRepository


class Reflector:
    def __init__(self, repo: ReflectionRepository) -> None:
        self.repo = repo

    def add_reflection(self, focus: int, task_id: UUID, complexity: Complexity) -> UUID:
        reflection = Reflection.create(
            focus=focus, task_id=task_id, complexity=complexity
        )

        self.repo.create_reflection(reflection=reflection)
        return reflection.id
