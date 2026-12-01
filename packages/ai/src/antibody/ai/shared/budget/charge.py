from pydantic_ai.messages import ModelResponse

from antibody.ai.shared.budget.schema import ModelPrices, RequestCharge, TokenCounts
from antibody.ai.shared.budget.track import calculate_cost_in_dollars
from antibody.ai.shared.models.enums import AgentRole

UNKNOWN_MODEL_NAME = "unknown"


def build_request_charge(
    role: AgentRole, prices: ModelPrices, response: ModelResponse
) -> RequestCharge:
    """Price one model response from the usage the provider reported.

    Args:
        role: The role that made the request.
        prices: Dollars per million tokens of the model.
        response: The model response with its usage.

    Returns:
        The tokens and the cost of the request.
    """
    usage = response.usage
    counts = TokenCounts(usage.input_tokens, usage.cache_read_tokens, usage.output_tokens)

    return RequestCharge(
        role=role,
        model_name=response.model_name or UNKNOWN_MODEL_NAME,
        counts=counts,
        reasoning_tokens=usage.output_reasoning_tokens,
        cost_in_dollars=calculate_cost_in_dollars(counts, prices),
    )
