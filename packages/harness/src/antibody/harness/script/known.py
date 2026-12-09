import re
from pathlib import Path

from pydantic import JsonValue

from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.node import parse_package_manifest
from antibody.harness.script.patterns import (
    CHECKING_CATEGORIES,
    CHECKING_SCRIPT_NAME_PATTERN,
    EXECUTABLES_BY_TOOL,
    JUST_RECIPE_PATTERN,
    JUSTFILE_PATHS,
    MAKE_TARGET_PATTERN,
    MAKEFILE_PATHS,
    PACKAGE_MANIFEST_PATH,
)
from antibody.harness.script.schema import KnownCommands
from antibody.harness.script.segments import split_segments


def _read_first_file(checkout_directory: Path, paths: tuple[str, ...]) -> str:
    for path in paths:
        text = read_regular_text_file(checkout_directory, path)

        if text is not None:
            return text

    return ""


def _list_names(pattern: re.Pattern[str], text: str) -> frozenset[str]:
    return frozenset(pattern.findall(text))


def _read_command(command: JsonValue) -> str:
    match command:
        case str():
            return command

        case _:
            return ""


def _list_script_executables(scripts: dict[str, JsonValue]) -> frozenset[str]:
    return frozenset(
        segment[0]
        for name, command in scripts.items()
        if CHECKING_SCRIPT_NAME_PATTERN.search(name)
        for segment in split_segments(_read_command(command))
    )


def _list_tool_executables(checkout_directory: Path) -> frozenset[str]:
    names: set[str] = set()

    for tool in detect_tools(checkout_directory):
        if tool.category not in CHECKING_CATEGORIES:
            continue

        names.add(tool.name.value)
        names.add(tool.name.value.replace("_", "-"))
        names.update(EXECUTABLES_BY_TOOL.get(tool.name, ()))

    return frozenset(names)


def find_known_commands(checkout_directory: Path) -> KnownCommands:
    """Collect the commands the repository manifests already declare.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        The package script names, the executables (detected linters, type checkers and test
        runners, plus the first word of every package script), the Makefile targets and the
        justfile recipes.
    """
    manifest_text = read_regular_text_file(checkout_directory, PACKAGE_MANIFEST_PATH)
    scripts = parse_package_manifest(manifest_text).scripts if manifest_text else {}

    return KnownCommands(
        package_script_names=frozenset(scripts),
        executables=_list_script_executables(scripts) | _list_tool_executables(checkout_directory),
        make_targets=_list_names(
            MAKE_TARGET_PATTERN, _read_first_file(checkout_directory, MAKEFILE_PATHS)
        ),
        just_recipes=_list_names(
            JUST_RECIPE_PATTERN, _read_first_file(checkout_directory, JUSTFILE_PATHS)
        ),
    )
