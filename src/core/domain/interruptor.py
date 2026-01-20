from uuid import UUID
from core.config.logger import get_logger
from core.domain.types import Interruption
from core.ports.interruption_repository import InterruptionRepository

log = get_logger(__name__)


class Interruptor:
    def __init__(self, repo: InterruptionRepository):
        self.repo = repo

    def add_interruption(self, title: str, task_id: UUID) -> UUID:
        interruption = Interruption.create(title=title, task_id=task_id)

        log.info("interruption occured", extra={"payload": interruption})
        return self.repo.create_interruption(interruption)

    def update_interruption(self, interruption_id: UUID) -> None:
        interruption = self.repo.get_interruption(interruption_id)
        interruption.stop()

        log.info("interruption stopped", extra={"payload": interruption})
        return self.repo.update_interruption(interruption_id, interruption)
