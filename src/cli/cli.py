"""
Cli commands
task add "title" --duration 60 --confidence 5 --focus 5 --complexity normal
task list
task done

interruption add "title"
interruption stop

reflect --focus 5 --complexity normal
"""
from typing import Annotated
from uuid import UUID
import typer

from core.ports import AppOrchestrator
from core.types import Complexity
from infra import init_db

app = typer.Typer()
task_app = typer.Typer()
interruption_app = typer.Typer()
reflection_app = typer.Typer()
inference_app = typer.Typer()

app.add_typer(task_app, name="task")
app.add_typer(interruption_app, name="interruption")
app.add_typer(reflection_app, name="reflection")
app.add_typer(inference_app, name="inference")


class State:
    service: AppOrchestrator | None = None


state = State()


def get_service() -> AppOrchestrator:
    if state.service is None:
        typer.secho("App not initialized.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    return state.service


# -- Setup ----------------------------------------------------
@app.command()
def init():
    typer.echo("Initializing database...")

    try:
        init_db()
        typer.secho("Database initialized successfully.", fg=typer.colors.GREEN)
    except Exception as e:
        typer.secho("Initialization failed.", fg=typer.colors.RED)
        raise typer.Exit(code=1)


# -- Tasks ----------------------------------------------------
@task_app.command("add")
def add_task(
    title: Annotated[str, typer.Argument(help="Task title")],
    duration: Annotated[
        int, typer.Option("--duration", "-d", help="Estimated duration in minutes")
    ] = 30,
    confidence: Annotated[int, typer.Option("--confidence", "-c", min=1, max=10)] = 5,
    focus: Annotated[int, typer.Option("--focus", "-f", min=1, max=10)] = 5,
    complexity: Annotated[
        Complexity, typer.Option("--complexity", "-x", case_sensitive=False)
    ] = Complexity.NORMAL,
):
    """Add a new task"""
    service = get_service()
    service.create_task(
        title=title,
        estimation_duration=duration,
        confidence=confidence,
        focus=focus,
        complexity=complexity,
    )
    typer.secho(f"Task '{title}' created.", fg=typer.colors.GREEN)


@task_app.command("list")
def list_tasks():
    """List all tasks"""
    service = get_service()
    tasks = service.list_tasks()

    for task in tasks:
        status = "✓" if task.end else "●"
        typer.secho(f"{status} [{task.id}] {task.title}")


@task_app.command("done")
def complete_task():
    """Mark the current task as complete"""
    service = get_service()
    service.complete_task()
    typer.secho("Task completed.", fg=typer.colors.GREEN)


# -- Interruptions ---------------------------------------------
@interruption_app.command("add")
def add_interruption(
    title: Annotated[str, typer.Argument(help="What interrupted you")],
):
    """Log an interruption"""
    service = get_service()
    service.create_interruption(title=title)
    typer.secho(f"Interruption '{title}' logged.", fg=typer.colors.YELLOW)


@interruption_app.command("stop")
def stop_interruption():
    """Stop the current Interruption"""
    service = get_service()
    service.stop_interruption()
    typer.secho("Interruption stopped.", fg=typer.colors.GREEN)


# -- Reflections ---------------------------------------------
@reflection_app.command("add")
def reflection_start(
    task_id: Annotated[UUID, typer.Option("-t")],
    focus: Annotated[int, typer.Option("--focus", "-f", min=1, max=10)] = 5,
    complexity: Annotated[
        Complexity, typer.Option("--complexity", "--c")
    ] = Complexity.NORMAL,
):
    """Add reflection to a task"""
    service = get_service()
    service.write_reflection(task_id=task_id, focus=focus, complexity=complexity)
    typer.secho(f"Reflection added for {task_id}", fg=typer.colors.GREEN)
