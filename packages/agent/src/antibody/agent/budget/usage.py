from pydantic_ai.usage import UsageLimits

from antibody.agent.budget.limits import REQUEST_LIMIT_PER_CALL, TOKENS_PER_PRICE_UNIT
from antibody.agent.budget.schema import ModelPrices, SequentialBudget
from antibody.agent.budget.track import remaining_budget_in_dollars


def build_usage_limits(budget: SequentialBudget, prices: ModelPrices) -> UsageLimits:
    """Derive the token limit of one call from the dollars that remain.

    The limit uses the higher of the two prices, so a call that reaches it
    can never cost more than what remains.

    Args:
        budget: The run budget.
        prices: Dollars per million tokens of the model.

    Returns:
        Usage limits for one agent run.
    """
    highest_price = max(
        prices.input_dollars_per_million_tokens, prices.output_dollars_per_million_tokens
    )

    affordable_tokens = remaining_budget_in_dollars(budget) / highest_price * TOKENS_PER_PRICE_UNIT

    return UsageLimits(
        request_limit=REQUEST_LIMIT_PER_CALL, total_tokens_limit=int(affordable_tokens)
    )
