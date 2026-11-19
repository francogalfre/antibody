import shlex

from antibody.trial.command.defaults import EMPTY_ARGUMENTS_MESSAGE
from antibody.trial.command.errors import CommandNotAllowedError


def parse_command_text(command: str) -> tuple[str, ...]:
    """Split a command line into an argument list without a shell.

    Args:
        command: Command line such as "bun run lint".

    Returns:
        The argument list, executable first.

    Raises:
        CommandNotAllowedError: When the command is empty.
    """
    arguments = tuple(shlex.split(command))

    if not arguments:
        raise CommandNotAllowedError(EMPTY_ARGUMENTS_MESSAGE)

    return arguments
