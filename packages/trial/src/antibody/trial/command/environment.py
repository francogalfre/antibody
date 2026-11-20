from collections.abc import Mapping

from antibody.trial.command.defaults import SAFE_ENVIRONMENT_NAMES


def build_command_environment(
    inherited_environment: Mapping[str, str], explicit_environment: Mapping[str, str]
) -> dict[str, str]:
    """Build a minimal environment that never forwards tokens on its own.

    Args:
        inherited_environment: The runner's own environment, filtered to safe names.
        explicit_environment: Variables the caller chose to pass, such as a coding agent key.

    Returns:
        The environment for the child process.
    """
    safe_environment = {
        name: inherited_environment[name]
        for name in SAFE_ENVIRONMENT_NAMES
        if name in inherited_environment
    }

    return {**safe_environment, **explicit_environment}
