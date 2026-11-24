import structlog
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded

from antibody.ai.budget.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.ai.budget.schema import BudgetedCall, TokenCounts
from antibody.ai.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    mark_budget_exhausted,
    record_spend,
)
from antibody.ai.budget.usage import build_usage_limits

logger = structlog.get_logger()


async def run_with_budget[DependenciesT, OutputT](
    agent: Agent[DependenciesT, OutputT], call: BudgetedCall[DependenciesT]
) -> AgentRunResult[OutputT]:
    """Run an agent once inside the budget and charge its cost.

    Args:
        agent: The agent to run.
        call: The role, prompt, history, dependencies, prices and budget of this call.

    Returns:
        The agent run.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
        ModelBehaviorError: When the model cannot produce a valid result.
    """
    ensure_budget_remains(call.budget)

    limits = build_usage_limits(call.budget, call.prices, call.role)

    try:
        run = await agent.run(
            call.prompt,
            deps=call.dependencies,
            message_history=call.history,
            usage_limits=limits,
        )

    except UsageLimitExceeded as error:
        mark_budget_exhausted(call.budget)
        raise BudgetExhaustedError from error

    except UnexpectedModelBehavior as error:
        logger.debug("agent.model_behavior_error", role=call.role.value, reason=error.message)
        raise ModelBehaviorError from error

    usage = run.usage
    counts = TokenCounts(usage.input_tokens, usage.cache_read_tokens, usage.output_tokens)
    cost = calculate_cost_in_dollars(counts, call.prices)
    record_spend(call.budget, cost)

    return run
