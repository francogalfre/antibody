from collections.abc import Mapping

from antibody.contracts.trial.schema import JudgeVerdict, TrialResult
from antibody.trial.compare.count import count_repeated_problems, count_undetermined_problems


def replace_verdicts(result: TrialResult, replacements: Mapping[int, JudgeVerdict]) -> TrialResult:
    """Swap some verdicts of a trial result and count the sides again.

    Args:
        result: The trial result written by the trial step.
        replacements: New verdicts by their position in the result verdicts.

    Returns:
        The result with the same runs, the new verdicts and counts that match them.
    """
    verdicts = tuple(
        replacements.get(index, verdict) for index, verdict in enumerate(result.verdicts)
    )
    without_patch = verdicts[: result.runs_per_side]
    with_patch = verdicts[result.runs_per_side :]

    return TrialResult(
        group_fingerprint=result.group_fingerprint,
        agent=result.agent,
        task_pull_request_number=result.task_pull_request_number,
        runs_per_side=result.runs_per_side,
        repeated_without_patch_count=count_repeated_problems(without_patch),
        repeated_with_patch_count=count_repeated_problems(with_patch),
        undetermined_without_patch_count=count_undetermined_problems(without_patch),
        undetermined_with_patch_count=count_undetermined_problems(with_patch),
        verdicts=verdicts,
    )
