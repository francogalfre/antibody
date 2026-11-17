from antibody.agent.budget.limits import TOKENS_PER_PRICE_UNIT
from antibody.agent.budget.schema import ModelPrices, SequentialBudget
from antibody.agent.errors.exceptions import BudgetExhaustedError


def calculate_cost_in_dollars(input_tokens: int, output_tokens: int, prices: ModelPrices) -> float:
    """Price a model call from its token counts.

    Args:
        input_tokens: Prompt tokens used.
        output_tokens: Response tokens used.
        prices: Dollars per million tokens of the model.

    Returns:
        The cost in dollars.
    """
    input_cost = input_tokens * prices.input_dollars_per_million_tokens
    output_cost = output_tokens * prices.output_dollars_per_million_tokens

    return (input_cost + output_cost) / TOKENS_PER_PRICE_UNIT


def record_spend(budget: SequentialBudget, cost_in_dollars: float) -> None:
    """Add a cost to the dollars already spent.

    Args:
        budget: The run budget.
        cost_in_dollars: Cost of the call that just finished.
    """
    budget.spent_in_dollars += cost_in_dollars


def remaining_budget_in_dollars(budget: SequentialBudget) -> float:
    """Tell how many dollars the run may still spend.

    Args:
        budget: The run budget.

    Returns:
        The remaining dollars, never below zero.
    """
    return max(budget.limit_in_dollars - budget.spent_in_dollars, 0.0)


def is_budget_exhausted(budget: SequentialBudget) -> bool:
    """Tell whether the run has used its whole budget.

    Args:
        budget: The run budget.

    Returns:
        True when nothing remains to spend.
    """
    return remaining_budget_in_dollars(budget) <= 0.0


def ensure_budget_remains(budget: SequentialBudget) -> None:
    """Stop the run before a call when the budget is gone.

    Args:
        budget: The run budget.

    Raises:
        BudgetExhaustedError: When nothing remains to spend.
    """
    if is_budget_exhausted(budget):
        raise BudgetExhaustedError


def mark_budget_exhausted(budget: SequentialBudget) -> None:
    """Count the whole limit as spent, after a call hit its token limit.

    Args:
        budget: The run budget.
    """
    budget.spent_in_dollars = max(budget.spent_in_dollars, budget.limit_in_dollars)
