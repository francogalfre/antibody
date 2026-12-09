import structlog
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.settings import ModelSettings

from antibody.ai.shared.budget.exceptions import ModelBehaviorError
from antibody.ai.shared.budget.limits import OUTPUT_TOKENS_LIMIT_PER_ROLE
from antibody.ai.shared.budget.meter import SpendMeter
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.budget.track import ensure_budget_remains
from antibody.ai.shared.budget.usage import build_usage_limits
from antibody.ai.shared.clock.guard import DeadlineGuard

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
        RunTimeExpiredError: When the wall-clock limit passes between two requests.
    """
    ensure_budget_remains(call.budget, call.estimated_cost_in_dollars)

    limits = build_usage_limits(call.role, is_revision=call.is_revision)
    meter = SpendMeter[DependenciesT](call.role, call.prices, call.budget)
    guards = [DeadlineGuard[DependenciesT](call.deadline)] if call.deadline else []
    output_tokens_limit = call.output_tokens_limit or OUTPUT_TOKENS_LIMIT_PER_ROLE[call.role]

    try:
        run = await agent.run(
            call.prompt,
            deps=call.dependencies,
            message_history=call.history,
            usage_limits=limits,
            model_settings=ModelSettings(max_tokens=output_tokens_limit),
            capabilities=[meter, *guards],
        )

    except UsageLimitExceeded as error:
        logger.debug("agent.request_limit_reached", role=call.role.value, reason=str(error))
        raise ModelBehaviorError from error

    except UnexpectedModelBehavior as error:
        logger.warning("agent.model_behavior_error", role=call.role.value, reason=error.message)
        raise ModelBehaviorError from error

    return run
