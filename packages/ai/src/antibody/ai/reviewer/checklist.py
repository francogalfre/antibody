from antibody.ai.reviewer.messages import (
    ADDRESSES_GROUP_REASON,
    APPROVAL_REASON,
    CAUSE_REASON,
    CONSISTENT_REASON,
    OVERALL_REJECTION_REASON,
    SMALLEST_CHANGE_REASON,
    STRONGEST_RUNG_REASON,
    TESTABLE_REASON,
)
from antibody.ai.reviewer.schema import ReviewChecklist, ReviewVerdict


def list_failed_reasons(checklist: ReviewChecklist) -> tuple[str, ...]:
    """Name the fixed sentence of every checklist item that was answered no.

    Args:
        checklist: The yes and no answers of the decision model.

    Returns:
        One fixed sentence per failed item, in checklist order.
    """
    answers_with_reasons = (
        (checklist.addresses_group, ADDRESSES_GROUP_REASON),
        (checklist.uses_strongest_rung, STRONGEST_RUNG_REASON),
        (checklist.is_smallest_change, SMALLEST_CHANGE_REASON),
        (checklist.is_consistent_with_harness, CONSISTENT_REASON),
        (checklist.respects_failure_cause, CAUSE_REASON),
        (checklist.has_testable_rules, TESTABLE_REASON),
    )

    return tuple(reason for is_passing, reason in answers_with_reasons if not is_passing)


def build_verdict_from_checklist(checklist: ReviewChecklist) -> ReviewVerdict:
    """Approve only when every item and the overall question are yes.

    Args:
        checklist: The yes and no answers of the decision model.

    Returns:
        The verdict, whose reasons are fixed sentences and never generated text.
    """
    failed_reasons = list_failed_reasons(checklist)

    if failed_reasons:
        return ReviewVerdict(is_approved=False, reasons=failed_reasons)

    if not checklist.is_approved:
        return ReviewVerdict(is_approved=False, reasons=(OVERALL_REJECTION_REASON,))

    return ReviewVerdict(is_approved=True, reasons=(APPROVAL_REASON,))
