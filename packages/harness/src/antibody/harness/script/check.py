from pathlib import Path

from antibody.harness.script.enums import ScriptRefusal
from antibody.harness.script.known import find_known_commands
from antibody.harness.script.patterns import (
    CHECK_SCRIPT_PATTERN,
    NODE_EXECUTE_WORDS,
    NODE_EXECUTORS,
    NODE_RUNNERS,
    PYTHON_INTERPRETERS,
    PYTHON_RUNNERS,
    SCAFFOLDING_COMMANDS,
    SHELL_EXTENSION,
    TARGET_RUNNERS,
)
from antibody.harness.script.schema import KnownCommands
from antibody.harness.script.segments import list_script_lines, split_segments
from antibody.harness.settings.commands import is_hook_command_unsafe


def _is_node_command_known(words: tuple[str, ...], known: KnownCommands) -> bool:
    arguments = words[1:]

    if not arguments:
        return False

    if words[0] in NODE_EXECUTORS:
        return arguments[0] in known.executables

    if arguments[0] == "run":
        return len(arguments) > 1 and arguments[1] in known.package_script_names

    if arguments[0] in NODE_EXECUTE_WORDS:
        return len(arguments) > 1 and arguments[1] in known.executables

    return arguments[0] in known.package_script_names


def _is_python_command_known(words: tuple[str, ...], known: KnownCommands) -> bool:
    if words[1:2] == ("-m",):
        return bool(words[2:]) and words[2] in known.executables

    return False


def _list_targets(runner: str, known: KnownCommands) -> frozenset[str]:
    return known.make_targets if runner == "make" else known.just_recipes


def is_command_known(words: tuple[str, ...], known: KnownCommands) -> bool:
    """Tell whether one shell command only uses what the repository manifests declare.

    Args:
        words: The words of one command, without environment assignments.
        known: The commands the repository declares.

    Returns:
        True for shell scaffolding, a declared package script, Makefile target or justfile
        recipe, or a detected tool, also behind `uv run`, `poetry run`, `npx` or `python -m`.
    """
    first = words[0]

    if first in SCAFFOLDING_COMMANDS:
        return True

    if first in NODE_RUNNERS | NODE_EXECUTORS:
        return _is_node_command_known(words, known)

    if first in PYTHON_RUNNERS:
        return words[1:2] == ("run",) and bool(words[2:]) and is_command_known(words[2:], known)

    if first in PYTHON_INTERPRETERS:
        return _is_python_command_known(words, known)

    if first in TARGET_RUNNERS:
        return words[1:2] != () and words[1] in _list_targets(first, known)

    return first in known.executables


def _find_line_refusal(line: str, known: KnownCommands) -> ScriptRefusal | None:
    if is_hook_command_unsafe(line):
        return ScriptRefusal.UNSAFE_COMMAND

    for words in split_segments(line):
        if not is_command_known(words, known):
            return ScriptRefusal.UNKNOWN_COMMAND

    return None


def _has_checking_command(lines: tuple[str, ...]) -> bool:
    return any(
        words[0] not in SCAFFOLDING_COMMANDS for line in lines for words in split_segments(line)
    )


def check_script_file(
    path: str, proposed_text: str | None, checkout_directory: Path
) -> ScriptRefusal | None:
    """Check that a check script only runs commands the repository already declares.

    Args:
        path: Path relative to the repository root.
        proposed_text: The content the patch writes, or None for a deletion.
        checkout_directory: Directory the repository is checked out in.

    Returns:
        A fixed refusal when the path is a `scripts/check.*` or `scripts/verify.*` file that is
        not shell, runs an unsafe command or runs a command no manifest declares, otherwise None.
    """
    path_match = CHECK_SCRIPT_PATTERN.fullmatch(path)

    if path_match is None or proposed_text is None:
        return None

    if path_match.group(1) != SHELL_EXTENSION:
        return ScriptRefusal.NOT_SHELL

    known = find_known_commands(checkout_directory)
    lines = list_script_lines(proposed_text)

    for line in lines:
        refusal = _find_line_refusal(line, known)

        if refusal is not None:
            return refusal

    if not _has_checking_command(lines):
        return ScriptRefusal.NO_COMMAND

    return None
