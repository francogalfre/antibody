from collections.abc import Mapping
from pathlib import Path

from antibody.ai.engineer.enums import CheckKind
from antibody.trial.command.policy import build_allowed_executables
from antibody.trial.command.real import SubprocessCommandRunner


def build_command_runner(
    checkout_directory: Path,
    commands: Mapping[CheckKind, str],
    inherited_environment: Mapping[str, str],
) -> SubprocessCommandRunner:
    """Build the runner that may start git, the coding agents and the repository checks."""
    allowed_executables = build_allowed_executables(tuple(commands.values()))

    return SubprocessCommandRunner(checkout_directory, allowed_executables, inherited_environment)
