from pathlib import Path

import pytest

from antibody.contracts.trial.enums import TrialAgent
from antibody.trial.agent.errors import CodingAgentUnavailableError
from antibody.trial.agent.run import run_coding_agent
from antibody.trial.agent.schema import CodingAgentRequest
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.real import SubprocessCommandRunner
from antibody.trial.command.schema import CommandOutcome, CommandRequest

MISSING_TOOL = "antibody-missing-tool"


def build_runner(directory: Path) -> SubprocessCommandRunner:
    return SubprocessCommandRunner(directory, frozenset({MISSING_TOOL}), {"PATH": str(directory)})


def test_a_missing_executable_gives_a_start_failure_outcome(tmp_path: Path) -> None:
    outcome = build_runner(tmp_path).run_command(
        CommandRequest(arguments=(MISSING_TOOL,), working_directory=tmp_path)
    )

    assert outcome.has_failed_to_start
    assert outcome.exit_code != 0
    assert not outcome.is_timed_out


def test_a_file_without_execute_permission_gives_a_start_failure_outcome(tmp_path: Path) -> None:
    tool = tmp_path / MISSING_TOOL
    tool.write_text("#!/bin/sh\n")
    tool.chmod(0o644)

    outcome = build_runner(tmp_path).run_command(
        CommandRequest(arguments=(MISSING_TOOL,), working_directory=tmp_path)
    )

    assert outcome.has_failed_to_start


def test_a_missing_coding_agent_is_reported_as_unavailable(tmp_path: Path) -> None:
    failure = CommandOutcome(
        exit_code=-2,
        standard_output="",
        standard_error="",
        is_timed_out=False,
        has_failed_to_start=True,
    )
    request = CodingAgentRequest(
        agent=TrialAgent.CLAUDE_CODE,
        task_title="Task",
        task_description="Do it",
        worktree_directory=tmp_path,
    )

    with pytest.raises(CodingAgentUnavailableError):
        run_coding_agent(ScriptedCommandRunner([failure]), request)
