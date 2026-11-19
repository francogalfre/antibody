from antibody.contracts.trial.schema import JudgeVerdict, TrialResult
from antibody.trial.compare.schema import TrialRequest

TRIAL_EVIDENCE_NOTE = "This is evidence, not proof."


def count_repeated_problems(verdicts: tuple[JudgeVerdict, ...]) -> int:
    """Count the runs where the judge saw the problem come back.

    Args:
        verdicts: One verdict per run on one side.

    Returns:
        How many verdicts say the problem repeated.
    """
    return sum(1 for verdict in verdicts if verdict.is_problem_repeated is True)


def count_undetermined_problems(verdicts: tuple[JudgeVerdict, ...]) -> int:
    """Count the runs the judge could not decide, so they are never read as a repeat or not.

    Args:
        verdicts: One verdict per run on one side.

    Returns:
        How many verdicts have no repeat answer.
    """
    return sum(1 for verdict in verdicts if verdict.is_problem_repeated is None)


def build_trial_result(
    request: TrialRequest,
    verdicts_without_patch: tuple[JudgeVerdict, ...],
    verdicts_with_patch: tuple[JudgeVerdict, ...],
) -> TrialResult:
    """Turn the verdicts of both sides into a trial result with honest counts.

    Args:
        request: The trial that was run.
        verdicts_without_patch: Verdicts from the unpatched side.
        verdicts_with_patch: Verdicts from the patched side.

    Returns:
        The trial result, with every verdict kept.
    """
    return TrialResult(
        group_fingerprint=request.group_fingerprint,
        agent=request.agent,
        task_pull_request_number=request.task_pull_request_number,
        runs_per_side=len(verdicts_without_patch),
        repeated_without_patch_count=count_repeated_problems(verdicts_without_patch),
        repeated_with_patch_count=count_repeated_problems(verdicts_with_patch),
        undetermined_without_patch_count=count_undetermined_problems(verdicts_without_patch),
        undetermined_with_patch_count=count_undetermined_problems(verdicts_with_patch),
        verdicts=verdicts_without_patch + verdicts_with_patch,
    )


def describe_trial_result(result: TrialResult) -> str:
    """Write the plain sentence that reports the counts and nothing more.

    Args:
        result: The trial result.

    Returns:
        A sentence such as "3 of 3 without the change repeated the problem, 0 of 3 with it."
    """
    runs = result.runs_per_side
    without_count = result.repeated_without_patch_count
    with_count = result.repeated_with_patch_count

    sentence = (
        f"{without_count} of {runs} without the change repeated the problem, "
        f"{with_count} of {runs} with it."
    )
    undetermined_without = result.undetermined_without_patch_count
    undetermined_with = result.undetermined_with_patch_count

    if undetermined_without or undetermined_with:
        sentence += (
            f" Undetermined, not counted: {undetermined_without} without the change, "
            f"{undetermined_with} with it."
        )

    return f"{sentence} {TRIAL_EVIDENCE_NOTE}"
