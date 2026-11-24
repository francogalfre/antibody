from antibody.ai.budget.exceptions import BudgetExhaustedError
from antibody.ai.budget.limits import TOKENS_PER_PRICE_UNIT
from antibody.ai.budget.schema import ModelPrices, SequentialBudget, TokenCounts


def calculate_cost_in_dollars(counts: TokenCounts, prices: ModelPrices) -> float:
    """Price a model call from its token counts, charging cached input at the cached price.

    Args:
        counts: Prompt tokens (cached ones included), cached prompt tokens and response tokens.
        prices: Dollars per million tokens of the model.

    Returns:
        The cost in dollars.
    """
    cached_price = prices.cached_input_dollars_per_million_tokens
    cached_tokens = counts.cached_input_tokens if cached_price is not None else 0
    fresh_tokens = counts.input_tokens - cached_tokens

    fresh_cost = fresh_tokens * prices.input_dollars_per_million_tokens
    cached_cost = cached_tokens * (cached_price or 0.0)
    output_cost = counts.output_tokens * prices.output_dollars_per_million_tokens

    return (fresh_cost + cached_cost + output_cost) / TOKENS_PER_PRICE_UNIT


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
