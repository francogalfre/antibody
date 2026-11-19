from antibody.trial.command.defaults import (
    EMPTY_ARGUMENTS_MESSAGE,
    EXECUTABLE_NOT_ALLOWED_MESSAGE,
    FORBIDDEN_EXECUTABLES,
)
from antibody.trial.command.errors import CommandNotAllowedError


def require_allowed_executable(
    arguments: tuple[str, ...], allowed_executables: frozenset[str]
) -> None:
    """Reject a command whose executable is not on the allowlist.

    Args:
        arguments: The argument list, executable first.
        allowed_executables: Bare executable names that may run.

    Raises:
        CommandNotAllowedError: When the list is empty, the executable is a shell, carries a
            path, or is not allowed.
    """
    if not arguments:
        raise CommandNotAllowedError(EMPTY_ARGUMENTS_MESSAGE)

    executable = arguments[0]
    is_allowed = executable in allowed_executables and executable not in FORBIDDEN_EXECUTABLES

    if not is_allowed or "/" in executable:
        raise CommandNotAllowedError(EXECUTABLE_NOT_ALLOWED_MESSAGE)
