import typer

from antibody.action.cli.commands import diagnose, run, scan, step


def build_app() -> typer.Typer:
    """Build the antibody command line."""
    app = typer.Typer(no_args_is_help=True)
    app.command("scan")(scan)
    app.command("diagnose")(diagnose)
    app.command("run")(run)
    app.command("step")(step)

    return app


def main() -> None:
    """Start the antibody command line."""
    build_app()()
