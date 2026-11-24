import structlog
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.settings import ModelSettings

from antibody.ai.budget.exceptions import ModelBehaviorError
from antibody.ai.budget.limits import OUTPUT_TOKENS_LIMIT_PER_ROLE
from antibody.ai.budget.meter import SpendMeter
from antibody.ai.budget.schema import BudgetedCall
from antibody.ai.budget.track import ensure_budget_remains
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
    ensure_budget_remains(call.budget, call.role, call.estimated_cost_in_dollars)

    limits = build_usage_limits(call.role)
    meter = SpendMeter[DependenciesT](call.role, call.prices, call.budget)

    try:
        run = await agent.run(
            call.prompt,
            deps=call.dependencies,
            message_history=call.history,
            usage_limits=limits,
            model_settings=ModelSettings(max_tokens=OUTPUT_TOKENS_LIMIT_PER_ROLE[call.role]),
            capabilities=[meter],
        )

    except UsageLimitExceeded as error:
        logger.debug("agent.request_limit_reached", role=call.role.value, reason=str(error))
        raise ModelBehaviorError from error

    except UnexpectedModelBehavior as error:
        logger.debug("agent.model_behavior_error", role=call.role.value, reason=error.message)
        raise ModelBehaviorError from error

    return run
