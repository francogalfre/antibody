from antibody.contracts.trial.schema import TrialResult
from antibody.trial.command.schema import CommandRunner
from antibody.trial.compare.count import build_trial_result
from antibody.trial.compare.enums import TrialSide
from antibody.trial.compare.runs import run_side
from antibody.trial.compare.schema import TrialJudge, TrialRequest


async def run_trial(runner: CommandRunner, judge: TrialJudge, request: TrialRequest) -> TrialResult:
    """Run the same old task three times without and three times with the patch.

    Args:
        runner: Runs git and the coding agent.
        judge: Decides whether the problem repeated in each run.
        request: The task, the base commit and the patch.

    Returns:
        The counts of repeated problems on each side, with every verdict.
    """
    verdicts_without_patch = await run_side(runner, judge, request, TrialSide.WITHOUT_PATCH)
    verdicts_with_patch = await run_side(runner, judge, request, TrialSide.WITH_PATCH)

    return build_trial_result(request, verdicts_without_patch, verdicts_with_patch)
