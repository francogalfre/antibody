import typer

from antibody.evals.cli.commands import agent, grouping


def build_app() -> typer.Typer:
    """Build the antibody-evals command line."""
    app = typer.Typer(no_args_is_help=True)
    app.command("grouping")(grouping)
    app.command("agent")(agent)

    return app


def main() -> None:
    """Start the antibody-evals command line."""
    build_app()()
