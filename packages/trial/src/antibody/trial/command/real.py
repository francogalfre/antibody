import subprocess
from collections.abc import Mapping
from pathlib import Path

from antibody.trial.command.defaults import (
    DIRECTORY_OUTSIDE_WORKSPACE_MESSAGE,
    STARTUP_FAILED_EXIT_CODE,
    STARTUP_FAILED_MESSAGE,
)
from antibody.trial.command.environment import build_command_environment
from antibody.trial.command.errors import CommandOutsideWorkspaceError
from antibody.trial.command.guard import require_allowed_executable
from antibody.trial.command.inside import is_path_inside_directory
from antibody.trial.command.schema import CommandOutcome, CommandRequest

TIMED_OUT_OUTCOME = CommandOutcome(
    exit_code=-1, standard_output="", standard_error="", is_timed_out=True
)
STARTUP_FAILED_OUTCOME = CommandOutcome(
    exit_code=STARTUP_FAILED_EXIT_CODE,
    standard_output="",
    standard_error=STARTUP_FAILED_MESSAGE,
    is_timed_out=False,
    has_failed_to_start=True,
)


def convert_completed_process(completed: subprocess.CompletedProcess[str]) -> CommandOutcome:
    """Turn a finished subprocess into a command outcome.

    Args:
        completed: The finished process.

    Returns:
        The exit code and captured output.
    """
    return CommandOutcome(
        exit_code=completed.returncode,
        standard_output=completed.stdout,
        standard_error=completed.stderr,
        is_timed_out=False,
    )


def execute_command(request: CommandRequest, environment: Mapping[str, str]) -> CommandOutcome:
    """Run an already validated command with subprocess, no shell, no input.

    Args:
        request: The validated command.
        environment: The complete environment for the child process.

    Returns:
        The exit code and captured output, flagged when the timeout was hit or the
        executable could not be started.
    """
    try:
        completed = subprocess.run(
            list(request.arguments),
            cwd=request.working_directory,
            env=dict(environment),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=request.timeout_in_seconds,
            stdin=subprocess.DEVNULL,
            shell=False,
            check=False,
        )

    except subprocess.TimeoutExpired:
        return TIMED_OUT_OUTCOME

    except (FileNotFoundError, PermissionError):
        return STARTUP_FAILED_OUTCOME

    return convert_completed_process(completed)


class SubprocessCommandRunner:
    def __init__(
        self,
        workspace_directory: Path,
        allowed_executables: frozenset[str],
        inherited_environment: Mapping[str, str],
    ) -> None:
        self.workspace_directory = workspace_directory
        self.allowed_executables = allowed_executables
        self.inherited_environment = inherited_environment

    def run_command(self, request: CommandRequest) -> CommandOutcome:
        """Run one allowed command without a shell, inside the workspace.

        Args:
            request: Arguments, working directory, explicit environment and timeout.

        Returns:
            The exit code and captured output, flagged when the timeout was hit.

        Raises:
            CommandNotAllowedError: When the executable is not allowed.
            CommandOutsideWorkspaceError: When the working directory leaves the workspace.
        """
        require_allowed_executable(request.arguments, self.allowed_executables)

        if not is_path_inside_directory(request.working_directory, self.workspace_directory):
            raise CommandOutsideWorkspaceError(DIRECTORY_OUTSIDE_WORKSPACE_MESSAGE)

        environment = build_command_environment(self.inherited_environment, request.environment)

        return execute_command(request, environment)
