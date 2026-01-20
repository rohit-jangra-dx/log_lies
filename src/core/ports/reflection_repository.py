from abc import ABC, abstractmethod
from typing import Iterable
from uuid import UUID

from core.domain.types import Reflection


class ReflectionRepository(ABC):
    @abstractmethod
    def create_reflection(self, reflection: Reflection) -> UUID:
        raise NotImplementedError

    @abstractmethod
    def get_reflection(self, reflection_id: UUID) -> Reflection:
        raise NotImplementedError

    @abstractmethod
    def list_reflection(self) -> Iterable[Reflection]:
        raise NotImplementedError
