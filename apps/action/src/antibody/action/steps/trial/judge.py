from collections.abc import Mapping

from antibody.action.steps.trial.limits import (
    CHECK_KIND_BY_RUNG,
    INCONCLUSIVE_EXCERPTS,
    JUDGE_METHOD_BY_CHECK_KIND,
    NO_SIGNAL_EXPLANATION,
)
from antibody.ai.engineer.enums import CheckKind
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.enums import JudgeMethod
from antibody.contracts.trial.schema import JudgeVerdict
from antibody.trial.check.run import run_check
from antibody.trial.check.schema import CheckRequest
from antibody.trial.command.schema import CommandRunner
from antibody.trial.compare.schema import RunToJudge
from antibody.trial.worktree.apply import apply_patch_to_worktree


def build_undetermined_verdict() -> JudgeVerdict:
    """Build the verdict for a run no deterministic check can decide."""
    return JudgeVerdict(
        is_problem_repeated=None,
        method=JudgeMethod.UNDETERMINED,
        explanation=NO_SIGNAL_EXPLANATION,
    )


class CheckTrialJudge:
    def __init__(
        self, runner: CommandRunner, commands: Mapping[CheckKind, str], patch: Patch
    ) -> None:
        self.runner = runner
        self.commands = commands
        self.patch = patch
        self.report_excerpts: list[str] = []

    async def judge_run(self, run: RunToJudge) -> JudgeVerdict:
        """Decide from the repository's own check exit status, never from a model.

        The patch is applied to the unpatched side too, so both sides are judged by the
        same guardrail. Without a matching check the run is undetermined.
        """
        self.report_excerpts.append(run.agent_report.output_excerpt)

        check_kind = CHECK_KIND_BY_RUNG.get(self.patch.rung)
        command = None if check_kind is None else self.commands.get(check_kind)

        if check_kind is None or command is None:
            return build_undetermined_verdict()

        if not run.is_patch_applied:
            apply_patch_to_worktree(run.worktree_directory, self.patch)

        result = run_check(
            self.runner, CheckRequest(command=command, worktree_directory=run.worktree_directory)
        )

        if result.output_excerpt in INCONCLUSIVE_EXCERPTS:
            return build_undetermined_verdict()

        return JudgeVerdict(
            is_problem_repeated=not result.is_passing,
            method=JUDGE_METHOD_BY_CHECK_KIND[check_kind],
            explanation=f"{check_kind.value} {'passed' if result.is_passing else 'failed'}.",
        )
