from uuid import UUID
from core.domain.types import Interruption
from core.ports.interruption_repository import InterruptionRepository


class Interruptor:
    def __init__(self, repo: InterruptionRepository):
        self.repo = repo

    def add_interruption(self, title: str, task_id: UUID) -> UUID:
        interruption = Interruption.create(title=title, task_id=task_id)

        return self.repo.create_interruption(interruption)

    def stop_interruption(self) -> None:
        interruption = self.repo.get_last_interruption()
        if interruption is None:
            return

        interruption.stop()
        self.repo.update_interruption(interruption.id, interruption)
