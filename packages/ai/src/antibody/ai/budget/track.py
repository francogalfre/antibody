from antibody.ai.budget.exceptions import BudgetExhaustedError
from antibody.ai.budget.limits import TOKENS_PER_PRICE_UNIT
from antibody.ai.budget.schema import ModelPrices, SequentialBudget, TokenCounts
from antibody.ai.models.enums import AgentRole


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


def spendable_limit_in_dollars(budget: SequentialBudget, role: AgentRole) -> float:
    """Tell how many dollars in total a role may spend, leaving the review reserve to the reviewer.

    Args:
        budget: The run budget.
        role: The role about to spend.

    Returns:
        The whole limit for the reviewer, the limit minus the review reserve for every other role.
    """
    if role is AgentRole.REVIEWER:
        return budget.limit_in_dollars

    return budget.limit_in_dollars - budget.reserved_for_review_in_dollars


def remaining_budget_in_dollars(budget: SequentialBudget, role: AgentRole) -> float:
    """Tell how many dollars a role may still spend.

    Args:
        budget: The run budget.
        role: The role about to spend.

    Returns:
        The remaining dollars, never below zero.
    """
    return max(spendable_limit_in_dollars(budget, role) - budget.spent_in_dollars, 0.0)


def is_budget_exhausted(budget: SequentialBudget, role: AgentRole) -> bool:
    """Tell whether a role has used everything it may spend.

    Args:
        budget: The run budget.
        role: The role about to spend.

    Returns:
        True when nothing remains for that role.
    """
    return remaining_budget_in_dollars(budget, role) <= 0.0


def should_stop_after_request(budget: SequentialBudget, role: AgentRole) -> bool:
    """Tell whether a role must stop after a request that was just charged.

    The reviewer never stops after the fact: its response is paid for and valid, and the check
    before the call already refused a review that could not be afforded.

    Args:
        budget: The run budget.
        role: The role that just made a request.

    Returns:
        True when the role has nothing left and is not the reviewer.
    """
    return role is not AgentRole.REVIEWER and is_budget_exhausted(budget, role)


def ensure_budget_remains(
    budget: SequentialBudget, role: AgentRole, estimated_cost_in_dollars: float = 0.0
) -> None:
    """Stop the run before a call when the role cannot afford it.

    Args:
        budget: The run budget.
        role: The role about to spend.
        estimated_cost_in_dollars: What the call is expected to cost.

    Raises:
        BudgetExhaustedError: When nothing remains, or less than the estimated cost remains.
    """
    remaining = remaining_budget_in_dollars(budget, role)

    if remaining <= 0.0 or remaining < estimated_cost_in_dollars:
        raise BudgetExhaustedError
