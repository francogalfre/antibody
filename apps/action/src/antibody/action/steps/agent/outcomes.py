from antibody.action.artifact.schema import UnpublishedPatch
from antibody.ai.engineer.schema import NoChangeNeeded
from antibody.ai.shared.loop.schema import BudgetExceeded, CaseOutcome, PatchDropped, PatchReady
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.contracts.report.schema import GroupOutcome


def find_fingerprint(case_file: CaseFile) -> str | None:
    """Name the group of a case file, or None for an initial vaccine."""
    return None if case_file.group is None else case_file.group.fingerprint


def describe_outcome(case_file: CaseFile, outcome: CaseOutcome) -> GroupOutcome:
    """Turn the typed outcome of one case into its line of the run report."""
    fingerprint = find_fingerprint(case_file)

    match outcome:
        case PatchReady():
            return GroupOutcome(group_fingerprint=fingerprint, kind=GroupOutcomeKind.PATCH_READY)
        case NoChangeNeeded(reason=reason):
            return GroupOutcome(
                group_fingerprint=fingerprint,
                kind=GroupOutcomeKind.NO_CHANGE_NEEDED,
                reasons=(reason,),
            )
        case PatchDropped(reasons=reasons):
            return GroupOutcome(
                group_fingerprint=fingerprint, kind=GroupOutcomeKind.DROPPED, reasons=reasons
            )
        case BudgetExceeded():
            return GroupOutcome(
                group_fingerprint=fingerprint, kind=GroupOutcomeKind.BUDGET_EXCEEDED
            )


def extract_unpublished_patches(outcomes: tuple[CaseOutcome, ...]) -> tuple[UnpublishedPatch, ...]:
    """Keep the patches that were proposed but never approved, with the reasons they stopped."""
    return tuple(
        UnpublishedPatch(patch=outcome.unpublished_patch, reasons=outcome.reasons)
        for outcome in outcomes
        if isinstance(outcome, PatchDropped) and outcome.unpublished_patch is not None
    )


def extract_patches(outcomes: tuple[CaseOutcome, ...]) -> tuple[Patch, ...]:
    """Keep the patches the reviewer approved."""
    return tuple(outcome.patch for outcome in outcomes if isinstance(outcome, PatchReady))
