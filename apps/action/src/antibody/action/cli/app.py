import os
from pathlib import Path

import typer

from antibody.action.cli.commands import diagnose, run, scan, step
from antibody.action.cli.logging import route_logs_to_standard_error
from antibody.action.cli.serve import serve
from antibody.action.dotenv.load import load_dotenv_file
from antibody.github.transport.errors import GitHubRequestError, TransientGitHubError

FAILURE_EXIT_CODE = 1
STEP_COMMAND_NAME = "step"
SERVE_COMMAND_NAME = "serve"


def load_local_environment(context: typer.Context) -> None:
    """Load the .env file of the current directory for local commands, never for a workflow step."""
    route_logs_to_standard_error()

    if context.invoked_subcommand not in (STEP_COMMAND_NAME, SERVE_COMMAND_NAME):
        load_dotenv_file(Path.cwd(), os.environ)


def build_app() -> typer.Typer:
    """Build the antibody command line."""
    app = typer.Typer(no_args_is_help=True, pretty_exceptions_enable=False)
    app.callback()(load_local_environment)
    app.command("scan")(scan)
    app.command("diagnose")(diagnose)
    app.command("run")(run)
    app.command("step")(step)
    app.command("serve")(serve)

    return app


def main() -> None:
    """Start the antibody command line and turn GitHub failures into one clear line.

    Raises:
        SystemExit: With a failure code when GitHub cannot answer.
    """
    try:
        build_app()()

    except (GitHubRequestError, TransientGitHubError) as error:
        typer.echo(f"antibody: {error}", err=True)
        raise SystemExit(FAILURE_EXIT_CODE) from error
