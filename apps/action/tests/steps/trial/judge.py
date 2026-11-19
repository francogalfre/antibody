from pathlib import Path

from antibody.action.steps.trial.judge import CheckTrialJudge
from antibody.action.testing.builders import build_group, build_patch
from antibody.agent.tools.enums import CheckKind
from antibody.contracts.patch.enums import GuardrailRung
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.enums import JudgeMethod
from antibody.trial.agent.schema import CodingAgentReport
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome
from antibody.trial.compare.schema import RunToJudge

GROUP = build_group((1, 2, 3))
COMMANDS = {CheckKind.LINT: "bun run lint", CheckKind.TESTS: "bun run test"}


def build_outcome(exit_code: int, *, is_timed_out: bool = False) -> CommandOutcome:
    return CommandOutcome(
        exit_code=exit_code, standard_output="", standard_error="", is_timed_out=is_timed_out
    )


def build_patch_with_rung(rung: GuardrailRung) -> Patch:
    return build_patch(("AGENTS.md",), GROUP).model_copy(update={"rung": rung})


def build_run(directory: Path, *, is_patch_applied: bool) -> RunToJudge:
    return RunToJudge(
        worktree_directory=directory,
        is_patch_applied=is_patch_applied,
        agent_report=CodingAgentReport(is_completed=True, output_excerpt=""),
    )


async def test_a_failing_lint_check_means_the_problem_repeated(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner([build_outcome(1)])
    judge = CheckTrialJudge(runner, COMMANDS, build_patch_with_rung(GuardrailRung.LINT_RULE))

    verdict = await judge.judge_run(build_run(tmp_path, is_patch_applied=True))

    assert verdict.is_problem_repeated is True
    assert verdict.method is JudgeMethod.LINT_RULE
    assert runner.requests[0].arguments == ("bun", "run", "lint")


async def test_a_passing_lint_check_means_the_problem_did_not_repeat(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner([build_outcome(0)])
    judge = CheckTrialJudge(runner, COMMANDS, build_patch_with_rung(GuardrailRung.LINT_RULE))

    verdict = await judge.judge_run(build_run(tmp_path, is_patch_applied=True))

    assert verdict.is_problem_repeated is False


async def test_the_unpatched_side_is_judged_with_the_patch_applied(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner([build_outcome(0)])
    judge = CheckTrialJudge(runner, COMMANDS, build_patch_with_rung(GuardrailRung.LINT_RULE))

    await judge.judge_run(build_run(tmp_path, is_patch_applied=False))

    assert (tmp_path / "AGENTS.md").exists()


async def test_a_rung_without_a_deterministic_check_is_undetermined(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner()
    judge = CheckTrialJudge(
        runner, COMMANDS, build_patch_with_rung(GuardrailRung.SCOPED_INSTRUCTION)
    )

    verdict = await judge.judge_run(build_run(tmp_path, is_patch_applied=True))

    assert verdict.is_problem_repeated is None
    assert verdict.method is JudgeMethod.UNDETERMINED
    assert runner.requests == []


async def test_a_missing_command_is_undetermined(tmp_path: Path) -> None:
    judge = CheckTrialJudge(
        ScriptedCommandRunner(), {}, build_patch_with_rung(GuardrailRung.LINT_RULE)
    )

    verdict = await judge.judge_run(build_run(tmp_path, is_patch_applied=True))

    assert verdict.method is JudgeMethod.UNDETERMINED


async def test_a_timed_out_check_is_undetermined(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner([build_outcome(-1, is_timed_out=True)])
    judge = CheckTrialJudge(runner, COMMANDS, build_patch_with_rung(GuardrailRung.LINT_RULE))

    verdict = await judge.judge_run(build_run(tmp_path, is_patch_applied=True))

    assert verdict.is_problem_repeated is None
