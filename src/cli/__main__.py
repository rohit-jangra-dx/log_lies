# Here goes the entrypoint
from core.domain import (
    AppService,
    TaskLog,
    ContextSwitcher,
    Interruptor,
    Reflector,
    Inferencer,
)
from infra.repository import (
    SqliteTaskRepository,
    SqliteContextSwitchRepository,
    SqliteInterruptionRepository,
    SqliteReflectionRepository,
    SqliteContextSwitchRepository,
)

from .cli import app, state
from . import inferencer_commands


def main():
    state.service = AppService(
        task_log=TaskLog(SqliteTaskRepository()),
        interruptor=Interruptor(SqliteInterruptionRepository()),
        context_switcher=ContextSwitcher(
            SqliteContextSwitchRepository(),
            SqliteTaskRepository(),
        ),
        reflector=Reflector(SqliteReflectionRepository()),
        inferencer=Inferencer(
            task_repo=SqliteTaskRepository(),
            interruption_repo=SqliteInterruptionRepository(),
            reflection_repo=SqliteReflectionRepository(),
            context_repo=SqliteContextSwitchRepository(),
        ),
    )

    app()
