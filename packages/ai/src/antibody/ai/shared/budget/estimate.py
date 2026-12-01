from antibody.ai.shared.budget.limits import (
    CHARACTERS_PER_TOKEN,
    ESTIMATED_REVIEW_OUTPUT_TOKENS,
    TOKENS_PER_PRICE_UNIT,
)
from antibody.ai.shared.budget.schema import ModelPrices


def estimate_review_cost_in_dollars(prompt: str, prices: ModelPrices) -> float:
    """Estimate what a review costs before it runs, with no prompt caching assumed.

    Args:
        prompt: The review message that will be sent.
        prices: Dollars per million tokens of the reviewer model.

    Returns:
        The estimated cost in dollars.
    """
    input_tokens = len(prompt) / CHARACTERS_PER_TOKEN

    input_cost = input_tokens * prices.input_dollars_per_million_tokens
    output_cost = ESTIMATED_REVIEW_OUTPUT_TOKENS * prices.output_dollars_per_million_tokens

    return (input_cost + output_cost) / TOKENS_PER_PRICE_UNIT
