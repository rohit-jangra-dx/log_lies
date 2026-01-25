from abc import ABC, abstractmethod
from typing import Iterable
from uuid import UUID

from core.domain.types import ContextSwitch


class ContextSwitchRepository(ABC):
    @abstractmethod
    def create(self, context_switch: ContextSwitch) -> UUID:
        raise NotImplementedError

    @abstractmethod
    def update(self, c_id: UUID, context_switch: ContextSwitch) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, c_id: UUID) -> ContextSwitch:
        raise NotImplementedError

    @abstractmethod
    def get_by_open(self) -> Iterable[ContextSwitch]:
        raise NotImplementedError

    @abstractmethod
    def list(self) -> Iterable[ContextSwitch]:
        raise NotImplementedError
