from uuid import UUID
from datetime import datetime, timezone, timedelta
from typing import Annotated
import typer

from .cli import inference_app, get_service
from core.types import Insight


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


@inference_app.command("week")
def inference_week():
    """Insights for the past 7 days"""
    service = get_service()
    end = datetime.now(timezone.utc)
    start = end - timedelta(weeks=1)
    insights = service.generate_insights_by_range(start=start, end=end)
    _print_insights_summary(insights)


@inference_app.command("day")
def inference_day():
    """Insights for today"""
    service = get_service()
    end = datetime.now(timezone.utc)
    start = end.replace(hour=0, minute=0, second=0, microsecond=0)
    insights = service.generate_insights_by_range(start=start, end=end)
    _print_insights_summary(insights)


@inference_app.command("range")
def inference_range(
    start: Annotated[datetime, typer.Option("--from", "-f", formats=["%Y-%m-%d"])],
    end: Annotated[datetime, typer.Option("--to", "-t", formats=["%Y-%m-%d"])],
):
    """Insights for a custom date range"""
    service = get_service()
    start = start.replace(tzinfo=timezone.utc)
    end = end.replace(tzinfo=timezone.utc, hour=23, minute=59, second=59)
    insights = service.generate_insights_by_range(start=start, end=end)
    _print_insights_summary(insights)


def _print_insights_summary(insights: list[Insight]) -> None:
    if not insights:
        typer.secho("No completed tasks in this range.", fg=typer.colors.YELLOW)
        return

    typer.secho(f"\n  {len(insights)} tasks\n", fg=typer.colors.BRIGHT_WHITE, bold=True)

    total_planned = sum(i.task_duration_insight.planned_minutes for i in insights)
    actuals = [
        i.task_duration_insight.actual_minutes
        for i in insights
        if i.task_duration_insight.actual_minutes
    ]
    total_actual = sum(actuals) if actuals else 0
    ratios = [
        i.task_duration_insight.error_ratio
        for i in insights
        if i.task_duration_insight.error_ratio
    ]
    avg_ratio = sum(ratios) / len(ratios) if ratios else None

    typer.secho("  Duration", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    total planned   {total_planned} min")
    typer.echo(f"    total actual    {total_actual} min")
    if avg_ratio:
        color = typer.colors.RED if avg_ratio > 1 else typer.colors.GREEN
        typer.secho(f"    avg error ratio {avg_ratio:.2f}x", fg=color)

    total_interruptions = sum(
        i.task_interruption_insight.interruption_count for i in insights
    )
    total_intr_mins = sum(
        i.task_interruption_insight.interruption_total_minutes for i in insights
    )
    typer.secho("\n  Interruptions", fg=typer.colors.CYAN, bold=True)
    typer.echo(f"    total count     {total_interruptions}")
    typer.echo(f"    total time      {total_intr_mins} min")

    calibrated = [
        i for i in insights if i.task_calibration_insight.difficulty_match is not None
    ]
    if calibrated:
        match_rate = sum(
            1 for i in calibrated if i.task_calibration_insight.difficulty_match
        ) / len(calibrated)
        typer.secho("\n  Calibration", fg=typer.colors.CYAN, bold=True)
        color = (
            typer.colors.GREEN
            if match_rate >= 0.7
            else typer.colors.YELLOW
            if match_rate >= 0.4
            else typer.colors.RED
        )
        typer.secho(f"    complexity match rate  {match_rate:.0%}", fg=color)

    typer.echo("")
    typer.secho("  Tasks", fg=typer.colors.CYAN, bold=True)
    for i in insights:
        ratio = i.task_duration_insight.error_ratio
        indicator = (
            "✓"
            if ratio and 0.8 <= ratio <= 1.2
            else "↑"
            if ratio and ratio > 1.2
            else "↓"
            if ratio
            else "●"
        )
        color = (
            typer.colors.GREEN
            if indicator == "✓"
            else typer.colors.RED
            if indicator == "↑"
            else typer.colors.YELLOW
        )
        typer.secho(f"    {indicator} {i.title}", fg=color, nl=False)
        if ratio:
            typer.echo(f"  ({ratio:.2f}x)")
        else:
            typer.echo("")
    typer.echo("")
