import re

from pydantic import JsonValue

from antibody.harness.settings.patterns import (
    HOOK_COMMAND_KEY,
    PROJECT_DIRECTORY_PLACEHOLDER,
    PROJECT_DIRECTORY_VARIABLE,
    UNSAFE_COMMAND_PATTERNS,
)


def collect_hook_commands(node: JsonValue) -> frozenset[str]:
    """Collect every hook command string found anywhere under a hooks value.

    Args:
        node: The parsed JSON value of the hooks key.

    Returns:
        The command strings, at any depth.
    """
    if isinstance(node, dict):
        commands = {
            value
            for key, value in node.items()
            if key == HOOK_COMMAND_KEY and isinstance(value, str)
        }

        for value in node.values():
            commands |= collect_hook_commands(value)

        return frozenset(commands)

    if isinstance(node, list):
        commands: set[str] = set()

        for entry in node:
            commands |= collect_hook_commands(entry)

        return frozenset(commands)

    return frozenset()


def is_hook_command_unsafe(command: str) -> bool:
    """Tell whether a hook command fetches, runs a shell string or leaves the repository.

    Args:
        command: The hook command line.

    Returns:
        True when an unsafe pattern matches once the project directory variable is removed.
    """
    inside_repository = re.sub(PROJECT_DIRECTORY_VARIABLE, PROJECT_DIRECTORY_PLACEHOLDER, command)

    return any(re.search(pattern, inside_repository) for pattern in UNSAFE_COMMAND_PATTERNS)
