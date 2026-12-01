from collections import Counter

from antibody.action.steps.agent.outcomes import describe_outcome
from antibody.ai.shared.loop.schema import CaseOutcome, PatchReady
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.evals.run.schema import AgentResult, PatchSummary


def summarize_patches(
    case_files: tuple[CaseFile, ...], outcomes: tuple[CaseOutcome, ...]
) -> tuple[PatchSummary, ...]:
    """Name the paths and the risk tier of every patch the reviewer approved."""
    return tuple(
        PatchSummary(
            group_label=case_file.group.label if case_file.group else "",
            risk_tier=outcome.patch.risk_tier,
            paths=tuple(file.path for file in outcome.patch.files),
        )
        for case_file, outcome in zip(case_files, outcomes, strict=True)
        if isinstance(outcome, PatchReady)
    )


def summarize_outcomes(
    fixture_name: str,
    case_files: tuple[CaseFile, ...],
    outcomes: tuple[CaseOutcome, ...],
    cost_in_dollars: float,
) -> AgentResult:
    """Count what happened to each group of a fixture.

    Args:
        fixture_name: The fixture that was run.
        case_files: The case file of each group, in run order.
        outcomes: The outcome of each case file, in the same order.
        cost_in_dollars: What the models cost for this fixture.

    Returns:
        The counts per outcome kind and the approved patches.
    """
    kinds = Counter(
        describe_outcome(case_file, outcome).kind
        for case_file, outcome in zip(case_files, outcomes, strict=True)
    )

    return AgentResult(
        fixture_name=fixture_name,
        group_count=len(case_files),
        patch_ready_count=kinds[GroupOutcomeKind.PATCH_READY],
        dropped_count=kinds[GroupOutcomeKind.DROPPED],
        no_change_count=kinds[GroupOutcomeKind.NO_CHANGE_NEEDED],
        budget_exceeded_count=kinds[GroupOutcomeKind.BUDGET_EXCEEDED],
        cost_in_dollars=cost_in_dollars,
        patches=summarize_patches(case_files, outcomes),
    )
