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


# -- Inference ------------------------------------------------
@inference_app.command("get")
def get_inference(task_id: Annotated[UUID, typer.Option("-t")]):
    """Get Inference on given Task"""
    service = get_service()
    insight = service.generate_insight(task_id=task_id)
    if insight is None:
        typer.secho("No insight found for this task.", fg=typer.colors.YELLOW)
        raise typer.Exit()

    # ── Header ──────────────────────────────────────────────
    typer.secho(f"\n  {insight.title}", fg=typer.colors.BRIGHT_WHITE, bold=True)
    status = "completed" if insight.end else "in progress"
    typer.secho(
        f"  {status} · started {insight.start.strftime('%b %d, %H:%M')}\n",
        fg=typer.colors.BRIGHT_BLACK,
    )

    # ── Duration ────────────────────────────────────────────
    d = insight.task_duration_insight
    typer.secho("  Duration", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    planned   {d.planned_minutes} min")
    if d.actual_minutes is not None:
        typer.echo(f"    actual    {d.actual_minutes} min")
    if d.error_ratio is not None:
        over = d.error_ratio > 1
        color = typer.colors.RED if over else typer.colors.GREEN
        label = f"{'over' if over else 'under'} by {abs(d.error_minutes)} min ({d.error_ratio:.2f}x)"  # type: ignore
        typer.secho(f"    estimate  {label}", fg=color)

    # ── Calibration ─────────────────────────────────────────
    c = insight.task_calibration_insight
    typer.secho("\n  Calibration", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    complexity   planned={c.planned_complexity.value}", nl=False)
    if c.reflected_complexity:
        match = "✓" if c.difficulty_match else "✗"
        color = typer.colors.GREEN if c.difficulty_match else typer.colors.RED
        typer.secho(f"  actual={c.reflected_complexity.value} {match}", fg=color)
    else:
        typer.echo("  actual=—")
    typer.echo(f"    confidence   {c.planned_confidence}/10", nl=False)
    if c.average_reflected_focus is not None:
        typer.echo(
            f"  avg focus={c.average_reflected_focus:.1f}/10 ({c.reflection_count} reflections)"
        )
    else:
        typer.echo("  no reflections yet")

    # ── Interruptions ────────────────────────────────────────
    i = insight.task_interruption_insight
    typer.secho("\n  Interruptions", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    count   {i.interruption_count}")
    if i.interruption_count > 0:
        typer.echo(f"    total   {i.interruption_total_minutes} min", nl=False)
        if i.interruption_ratio is not None:
            typer.secho(
                f"  ({i.interruption_ratio:.0%} of task time)", fg=typer.colors.YELLOW
            )
        else:
            typer.echo("")

    # ── Context Switches ────────────────────────────────────
    cs = insight.task_context_switch_insight
    typer.secho("\n  Context Switches", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    in    {cs.context_switches_in}")
    typer.echo(f"    out   {cs.context_switches_out}")
    if cs.context_switch_rate_per_hour is not None:
        typer.echo(f"    rate  {cs.context_switch_rate_per_hour:.1f}/hr")

    typer.echo("")


"""
Output will look like:
  Fix login bug
  in progress · started Mar 21, 10:51

  Duration
    planned   60 min
    actual    85 min
    estimate  over by 25 min (1.4x)

  Calibration
    complexity   planned=Normal  actual=Hard ✗
    confidence   7/10  avg focus=6.2/10 (2 reflections)

  Interruptions
    count   3
    total   12 min  (14% of task time)

  Context Switches
    in    1
    out   2
    rate  1.4/hr
"""
