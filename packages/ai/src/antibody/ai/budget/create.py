from antibody.ai.budget.limits import REVIEW_RESERVE_FRACTION
from antibody.ai.budget.schema import SequentialBudget


def create_run_budget(limit_in_dollars: float) -> SequentialBudget:
    """Create the budget of a run, holding back a fraction of it for the reviews.

    Args:
        limit_in_dollars: The most the run may spend.

    Returns:
        A budget whose non-reviewer roles stop before the reserve.
    """
    return SequentialBudget(
        limit_in_dollars=limit_in_dollars,
        reserved_for_review_in_dollars=limit_in_dollars * REVIEW_RESERVE_FRACTION,
    )
