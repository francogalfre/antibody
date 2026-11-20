from pathlib import Path

from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile
from antibody.contracts.trial.enums import JudgeMethod, TrialAgent
from antibody.contracts.trial.schema import JudgeVerdict
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.compare.count import describe_trial_result
from antibody.trial.compare.schema import RunToJudge, TrialRequest
from antibody.trial.compare.trial import run_trial


class ScriptedJudge:
    def __init__(self, repeats_without_patch: int, repeats_with_patch: int) -> None:
        self.repeats_without_patch = repeats_without_patch
        self.repeats_with_patch = repeats_with_patch
        self.seen_runs: list[RunToJudge] = []

    async def judge_run(self, run: RunToJudge) -> JudgeVerdict:
        """Repeat the problem for the first N runs of each side, then stop."""
        self.seen_runs.append(run)
        limit = self.repeats_with_patch if run.is_patch_applied else self.repeats_without_patch
        previous_runs_on_side = sum(
            1 for seen in self.seen_runs[:-1] if seen.is_patch_applied == run.is_patch_applied
        )

        return JudgeVerdict(
            is_problem_repeated=previous_runs_on_side < limit,
            method=JudgeMethod.MODEL,
            explanation="scripted",
        )


def build_request(tmp_path: Path) -> TrialRequest:
    patch = Patch(
        mode=RunMode.IMPROVEMENT,
        group_fingerprint="group",
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        risk_tier=RiskTier.STANDARD,
        title="Add rule",
        summary="summary",
        reasoning="reasoning",
        files=(
            PatchFile(path="AGENTS.md", action=PatchAction.CREATE, content="rule", reason="why"),
        ),
        evidence_urls=("https://example.com/1",),
    )

    return TrialRequest(
        group_fingerprint="group",
        agent=TrialAgent.CLAUDE_CODE,
        task_pull_request_number=7,
        task_title="Add login",
        task_description="Add a login form.",
        repository_directory=tmp_path / "repository",
        workspace_directory=tmp_path / "workspace",
        base_commit_sha="abc1234",
        patch=patch,
    )


async def test_counts_come_from_three_runs_per_side(tmp_path: Path) -> None:
    judge = ScriptedJudge(repeats_without_patch=3, repeats_with_patch=0)
    runner = ScriptedCommandRunner()

    result = await run_trial(runner, judge, build_request(tmp_path))

    assert result.repeated_without_patch_count == 3
    assert result.repeated_with_patch_count == 0
    assert len(result.verdicts) == 6
    assert len(judge.seen_runs) == 6
    assert describe_trial_result(result) == (
        "3 of 3 without the change repeated the problem, 0 of 3 with it. "
        "This is evidence, not proof."
    )


async def test_patch_is_applied_only_on_the_patched_side(tmp_path: Path) -> None:
    judge = ScriptedJudge(repeats_without_patch=1, repeats_with_patch=1)
    request = build_request(tmp_path)

    await run_trial(ScriptedCommandRunner(), judge, request)

    patched_runs = [run for run in judge.seen_runs if run.is_patch_applied]
    unpatched_runs = [run for run in judge.seen_runs if not run.is_patch_applied]

    assert all((run.worktree_directory / "AGENTS.md").exists() for run in patched_runs)
    assert not any((run.worktree_directory / "AGENTS.md").exists() for run in unpatched_runs)


async def test_every_run_removes_its_worktree(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner()

    await run_trial(runner, ScriptedJudge(0, 0), build_request(tmp_path))

    removals = [r for r in runner.requests if r.arguments[:3] == ("git", "worktree", "remove")]

    assert len(removals) == 6


class UndeterminedJudge:
    async def judge_run(self, run: RunToJudge) -> JudgeVerdict:
        """Never decide."""
        return JudgeVerdict(
            is_problem_repeated=None,
            method=JudgeMethod.UNDETERMINED,
            explanation=f"No deterministic check for {run.worktree_directory.name}.",
        )


async def test_undetermined_runs_are_counted_apart_and_never_as_repeated(tmp_path: Path) -> None:
    result = await run_trial(ScriptedCommandRunner(), UndeterminedJudge(), build_request(tmp_path))

    assert result.repeated_without_patch_count == 0
    assert result.repeated_with_patch_count == 0
    assert result.undetermined_without_patch_count == 3
    assert result.undetermined_with_patch_count == 3
    assert "Undetermined, not counted: 3 without the change, 3 with it." in describe_trial_result(
        result
    )
