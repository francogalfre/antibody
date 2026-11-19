import typer

from antibody.action.cli.commands import diagnose, run, scan, step
from antibody.github.transport.errors import GitHubRequestError, TransientGitHubError

FAILURE_EXIT_CODE = 1


def build_app() -> typer.Typer:
    """Build the antibody command line."""
    app = typer.Typer(no_args_is_help=True, pretty_exceptions_enable=False)
    app.command("scan")(scan)
    app.command("diagnose")(diagnose)
    app.command("run")(run)
    app.command("step")(step)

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
