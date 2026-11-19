from antibody.trial.command.defaults import ALLOWED_EXECUTABLES
from antibody.trial.command.guard import require_allowed_executable
from antibody.trial.command.parse import parse_command_text


def build_allowed_executables(check_commands: tuple[str, ...]) -> frozenset[str]:
    """Add the executables of the repository check commands to the fixed allowlist.

    Args:
        check_commands: Check command lines from the repository configuration.

    Returns:
        The fixed allowlist plus each check command's executable.

    Raises:
        CommandNotAllowedError: When a check command is empty, a shell or carries a path.
    """
    check_arguments = tuple(parse_command_text(command) for command in check_commands)
    check_executables = frozenset(arguments[0] for arguments in check_arguments)
    allowed_executables = ALLOWED_EXECUTABLES | check_executables

    for arguments in check_arguments:
        require_allowed_executable(arguments, allowed_executables)

    return allowed_executables
