from pydantic_ai.usage import UsageLimits

from antibody.agent.budget.limits import REQUEST_LIMIT_PER_ROLE, TOKENS_PER_PRICE_UNIT
from antibody.agent.budget.schema import ModelPrices, SequentialBudget
from antibody.agent.budget.track import remaining_budget_in_dollars
from antibody.agent.preset.enums import AgentRole


def build_usage_limits(
    budget: SequentialBudget, prices: ModelPrices, role: AgentRole
) -> UsageLimits:
    """Derive the limits of one call from its role and the dollars that remain.

    The token limit uses the higher of the two prices, so a call that reaches it
    can never cost more than what remains.

    Args:
        budget: The run budget.
        prices: Dollars per million tokens of the model.
        role: The role making the call, which sets its request limit.

    Returns:
        Usage limits for one agent run.
    """
    highest_price = max(
        prices.input_dollars_per_million_tokens, prices.output_dollars_per_million_tokens
    )

    affordable_tokens = remaining_budget_in_dollars(budget) / highest_price * TOKENS_PER_PRICE_UNIT

    return UsageLimits(
        request_limit=REQUEST_LIMIT_PER_ROLE[role], total_tokens_limit=int(affordable_tokens)
    )
