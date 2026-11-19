from pathlib import Path

from antibody.action.adapters.checker import SandboxCheckRunner
from antibody.agent.tools.enums import CheckKind
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome

HEAD_SHA = "a" * 40


def outcome(output: str = "", exit_code: int = 0) -> CommandOutcome:
    return CommandOutcome(
        exit_code=exit_code, standard_output=output, standard_error="", is_timed_out=False
    )


def build_staged_file() -> PatchFile:
    return PatchFile(
        path="AGENTS.md", action=PatchAction.CREATE, content="Rule.\n", reason="New rule."
    )


def test_missing_command_gives_a_failing_result_without_running_anything(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner()

    result = SandboxCheckRunner(tmp_path, runner, {}).run_check(CheckKind.LINT, ())

    assert result.is_passing is False
    assert runner.requests == []


def test_check_runs_in_a_throwaway_worktree_with_the_staged_files(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner([outcome(HEAD_SHA), outcome(), outcome("all good"), outcome()])
    check_runner = SandboxCheckRunner(tmp_path, runner, {CheckKind.LINT: "bun run lint"})

    result = check_runner.run_check(CheckKind.LINT, (build_staged_file(),))

    commands = [request.arguments for request in runner.requests]
    assert result.is_passing is True
    assert commands[2] == ("bun", "run", "lint")
    assert commands[3][:3] == ("git", "worktree", "remove")
    assert (tmp_path / ".antibody/run/sandbox/AGENTS.md").read_text() == "Rule.\n"
