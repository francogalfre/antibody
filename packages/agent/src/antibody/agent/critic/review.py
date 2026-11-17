from pydantic_ai import Agent
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded

from antibody.agent.budget.track import (
    calculate_cost_in_dollars,
    ensure_budget_remains,
    mark_budget_exhausted,
    record_spend,
)
from antibody.agent.budget.usage import build_usage_limits
from antibody.agent.critic.schema import CriticVerdict, ReviewRequest
from antibody.agent.errors.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.agent.prompt.load import load_critic_prompt
from antibody.agent.prompt.render import render_review_request


async def review_patch(request: ReviewRequest) -> CriticVerdict:
    """Ask the critic to approve or reject a proposed patch.

    Args:
        request: The patch, its case file, the critic model and the run budget.

    Returns:
        The critic verdict with its reasons.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the review.
        ModelBehaviorError: When the critic cannot produce a valid verdict.
    """
    ensure_budget_remains(request.budget)
    agent = Agent(
        request.critic.model,
        output_type=CriticVerdict,
        instructions=load_critic_prompt(),
        name="antibody_critic",
    )
    limits = build_usage_limits(request.budget, request.critic.prices)
    try:
        run = await agent.run(
            render_review_request(request.case_file, request.patch), usage_limits=limits
        )
    except UsageLimitExceeded as error:
        mark_budget_exhausted(request.budget)
        raise BudgetExhaustedError from error
    except UnexpectedModelBehavior as error:
        raise ModelBehaviorError(str(error)) from error
    usage = run.usage
    record_spend(
        request.budget,
        calculate_cost_in_dollars(usage.input_tokens, usage.output_tokens, request.critic.prices),
    )
    return run.output
