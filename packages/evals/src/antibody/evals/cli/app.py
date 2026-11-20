import os
from pathlib import Path

import typer

from antibody.action.dotenv.load import load_dotenv_file
from antibody.evals.cli.commands import agent, grouping


def load_local_environment() -> None:
    """Load the .env file of the current directory before the options read the environment."""
    load_dotenv_file(Path.cwd(), os.environ)


def build_app() -> typer.Typer:
    """Build the antibody-evals command line."""
    app = typer.Typer(no_args_is_help=True)
    app.callback()(load_local_environment)
    app.command("grouping")(grouping)
    app.command("agent")(agent)

    return app


def main() -> None:
    """Start the antibody-evals command line."""
    build_app()()
