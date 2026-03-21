from abc import ABC, abstractmethod
from typing import Iterable
from uuid import UUID

from core.domain.types import Interruption


class InterruptionRepository(ABC):
    @abstractmethod
    def create_interruption(self, interruption: Interruption) -> UUID:
        raise NotImplementedError

    @abstractmethod
    def get_interruption(self, interruption_id: UUID) -> Interruption:
        raise NotImplementedError

    @abstractmethod
    def get_last_interruption(self) -> Interruption | None:
        raise NotImplemented

    @abstractmethod
    def update_interruption(
        self, interruption_id: UUID, interruption: Interruption
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_interruptions(self) -> Iterable[Interruption]:
        raise NotImplementedError
