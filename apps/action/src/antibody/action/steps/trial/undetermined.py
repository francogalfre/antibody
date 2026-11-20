from collections.abc import Sequence

from antibody.action.artifact.schema import UndeterminedRun
from antibody.contracts.group.schema import Group
from antibody.contracts.trial.enums import JudgeMethod
from antibody.contracts.trial.schema import TrialResult


def list_undetermined_runs(
    result_index: int, result: TrialResult, report_excerpts: Sequence[str]
) -> tuple[UndeterminedRun, ...]:
    """Keep the agent report of every run no check could decide.

    The judge is called once per run, in the order of the verdicts, so the position of a
    report is the position of its verdict.

    Args:
        result_index: Position of the result in the trial artifact.
        result: The trial result with every verdict.
        report_excerpts: The agent report of each run, in run order.

    Returns:
        One entry per undetermined verdict, with the report the later judge step reads.
    """
    return tuple(
        UndeterminedRun(result_index=result_index, verdict_index=index, report_excerpt=excerpt)
        for index, (verdict, excerpt) in enumerate(
            zip(result.verdicts, report_excerpts, strict=True)
        )
        if verdict.method is JudgeMethod.UNDETERMINED
    )


def describe_problem(group: Group) -> str:
    """Name the problem the group's comments describe, in the reader's own words.

    Args:
        group: The recurring group the patch answers.

    Returns:
        The first reader label of the group, or the group label when none was read.
    """
    for finding in group.findings:
        if finding.interpretation is not None:
            return finding.interpretation.problem

    return group.label
