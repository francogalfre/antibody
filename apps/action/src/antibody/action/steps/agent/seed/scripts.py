from pathlib import Path

from antibody.action.steps.agent.seed.limits import (
    COMMAND_MAX_CHARACTERS,
    COMMANDS_MAX_COUNT,
    PACKAGE_MANIFEST_PATH,
    SCRIPT_NAMES,
)
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.node import parse_package_manifest


def build_command_lines(checkout_directory: Path) -> tuple[str, ...]:
    """List the well known scripts of the root package.json as short memory lines.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        One line per script found, in a fixed order, each command cut to a short length.
    """
    text = read_regular_text_file(checkout_directory, PACKAGE_MANIFEST_PATH)

    if text is None:
        return ()

    scripts = parse_package_manifest(text).scripts
    lines: list[str] = []

    for name in SCRIPT_NAMES:
        match scripts.get(name):
            case str() as command:
                lines.append(
                    f"`{name}` runs `{command[:COMMAND_MAX_CHARACTERS]}` (package.json script)."
                )

            case _:
                continue

    return tuple(lines[:COMMANDS_MAX_COUNT])
