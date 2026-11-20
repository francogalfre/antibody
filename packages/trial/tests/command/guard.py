from pathlib import Path

import pytest

from antibody.trial.command.environment import build_command_environment
from antibody.trial.command.errors import CommandNotAllowedError, CommandOutsideWorkspaceError
from antibody.trial.command.guard import require_allowed_executable
from antibody.trial.command.policy import build_allowed_executables
from antibody.trial.command.real import SubprocessCommandRunner
from antibody.trial.command.schema import CommandRequest

ALLOWED = frozenset({"git", "claude", "codex"})


def test_git_is_allowed() -> None:
    require_allowed_executable(("git", "status"), ALLOWED)


def test_unknown_executable_is_rejected() -> None:
    with pytest.raises(CommandNotAllowedError):
        require_allowed_executable(("curl", "https://example.com"), ALLOWED)


def test_executable_with_a_path_is_rejected() -> None:
    with pytest.raises(CommandNotAllowedError):
        require_allowed_executable(("/usr/bin/git", "status"), frozenset({"/usr/bin/git"}))


def test_shell_is_rejected_even_when_listed() -> None:
    with pytest.raises(CommandNotAllowedError):
        require_allowed_executable(("bash", "-c", "ls"), frozenset({"bash"}))


def test_empty_command_is_rejected() -> None:
    with pytest.raises(CommandNotAllowedError):
        require_allowed_executable((), ALLOWED)


def test_check_executable_joins_the_allowlist() -> None:
    allowed = build_allowed_executables(("bun run lint",))

    assert "bun" in allowed
    assert "git" in allowed


def test_shell_check_command_is_rejected() -> None:
    with pytest.raises(CommandNotAllowedError):
        build_allowed_executables(("bash -c 'make lint'",))


def test_tokens_are_not_forwarded_unless_passed() -> None:
    inherited = {"PATH": "/bin", "GITHUB_TOKEN": "secret", "ANTHROPIC_API_KEY": "key"}

    environment = build_command_environment(inherited, {"ANTHROPIC_API_KEY": "explicit"})

    assert environment == {"PATH": "/bin", "ANTHROPIC_API_KEY": "explicit"}


def test_runner_rejects_a_directory_outside_the_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    runner = SubprocessCommandRunner(workspace, ALLOWED, {})

    with pytest.raises(CommandOutsideWorkspaceError):
        runner.run_command(CommandRequest(arguments=("git", "status"), working_directory=tmp_path))
