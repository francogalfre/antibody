from antibody.ai.shared.budget.schema import SequentialBudget


def create_run_budget(limit_in_dollars: float) -> SequentialBudget:
    """Create the budget of a run.

    Args:
        limit_in_dollars: The most the run may spend, a safety net above the real limits.

    Returns:
        A budget with nothing spent.
    """
    return SequentialBudget(limit_in_dollars=limit_in_dollars)
