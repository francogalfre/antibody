from pydantic_ai import Agent

from antibody.agent.critic.schema import CriticVerdict, ReviewRequest
from antibody.agent.loop.budgeted import run_with_budget
from antibody.agent.loop.schema import BudgetedCall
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
    agent = Agent(
        request.critic.model,
        output_type=CriticVerdict,
        instructions=load_critic_prompt(),
        name="antibody_critic",
    )

    call = BudgetedCall(
        prompt=render_review_request(request.case_file, request.patch),
        prices=request.critic.prices,
        budget=request.budget,
        dependencies=None,
    )

    run = await run_with_budget(agent, call)

    return run.output
