import typer

from core.ports.orchestrator import AppOrchestrator
from infra import init_db

app = typer.Typer()


class State:
    service: AppOrchestrator | None = None


state = State()


@app.command()
def init():
    typer.echo("Initializing database...")

    try:
        init_db()
        typer.secho("Database initialized successfully.", fg=typer.colors.GREEN)
    except Exception as e:
        typer.secho("Initialization failed.", fg=typer.colors.RED)
        raise typer.Exit(code=1)


@app.command()
def hello():
    typer.echo("Hello bet..")


"""
What I need to do today,
- build the orchestrator that acts between domain and cli
- init command that will initiates the db store and other stuff
"""
