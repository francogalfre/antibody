from collections.abc import Mapping
from typing import TextIO

MASK_COMMAND_PREFIX = "::add-mask::"
GITHUB_ACTIONS_VARIABLE = "GITHUB_ACTIONS"
GITHUB_ACTIONS_ENABLED_VALUE = "true"


def is_running_in_github_actions(environment: Mapping[str, str]) -> bool:
    """Tell whether the process runs as a GitHub Actions step.

    Args:
        environment: The process environment.

    Returns:
        True when the runner set GITHUB_ACTIONS to true.
    """
    return environment.get(GITHUB_ACTIONS_VARIABLE) == GITHUB_ACTIONS_ENABLED_VALUE


def mask_secret(secret: str, output: TextIO, environment: Mapping[str, str]) -> None:
    """Tell GitHub Actions to mask a secret in every later log line.

    Outside GitHub Actions nothing reads the mask command, so it would print the secret.
    Nothing is written there.

    Args:
        secret: A secret fetched at run time, such as the model key from OIDC.
        output: The stream the runner reads workflow commands from. The secret is never logged.
        environment: The process environment, which tells whether a runner reads the output.
    """
    if not is_running_in_github_actions(environment):
        return

    output.write(f"{MASK_COMMAND_PREFIX}{secret}\n")
    output.flush()
