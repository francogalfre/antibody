from pathlib import Path

from antibody.contracts.trial.enums import TrialAgent
from antibody.trial.agent.command import build_agent_arguments, build_task_text
from antibody.trial.agent.run import run_coding_agent
from antibody.trial.agent.schema import CodingAgentRequest
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome

WORKTREE = Path("/workspace/side-0")


def test_task_is_title_and_description_only() -> None:
    task = build_task_text("-Fix login", "Handle empty passwords.")

    assert task == "Task: -Fix login\n\nHandle empty passwords."


def test_claude_code_is_limited_to_reading_and_editing() -> None:
    arguments = build_agent_arguments(TrialAgent.CLAUDE_CODE, "Task: x", WORKTREE)

    assert arguments == (
        "claude",
        "-p",
        "Task: x",
        "--allowedTools",
        "Read,Edit,Write,Glob,Grep",
        "--permission-mode",
        "acceptEdits",
        "--output-format",
        "json",
    )


def test_codex_runs_in_a_workspace_write_sandbox() -> None:
    arguments = build_agent_arguments(TrialAgent.CODEX, "Task: x", WORKTREE)

    assert arguments[:3] == ("codex", "exec", "--sandbox")
    assert "workspace-write" in arguments
    assert arguments[-1] == "Task: x"


def test_agent_credential_is_passed_only_through_the_environment() -> None:
    runner = ScriptedCommandRunner()
    request = CodingAgentRequest(
        agent=TrialAgent.CLAUDE_CODE,
        task_title="Title",
        task_description="Description",
        worktree_directory=WORKTREE,
        credential_environment={"ANTHROPIC_API_KEY": "key"},
    )

    report = run_coding_agent(runner, request)

    assert runner.requests[0].environment == {"ANTHROPIC_API_KEY": "key"}
    assert runner.requests[0].working_directory == WORKTREE
    assert report.is_completed


def test_failed_agent_is_not_completed() -> None:
    failure = CommandOutcome(
        exit_code=2, standard_output="boom", standard_error="", is_timed_out=False
    )
    request = CodingAgentRequest(
        agent=TrialAgent.CODEX,
        task_title="Title",
        task_description="Description",
        worktree_directory=WORKTREE,
    )

    report = run_coding_agent(ScriptedCommandRunner([failure]), request)

    assert not report.is_completed
    assert report.output_excerpt == "boom"
