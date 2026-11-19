from pydantic_ai import Agent
from pydantic_ai.capabilities import Caching

from antibody.agent.budget.call import run_with_budget
from antibody.agent.budget.schema import BudgetedCall
from antibody.agent.critic.schema import CriticVerdict, ReviewRequest
from antibody.agent.preset.enums import AgentRole
from antibody.agent.prompt.load import load_role_prompt
from antibody.agent.prompt.review import render_review_request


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
        instructions=load_role_prompt(AgentRole.CRITIC),
        model_settings=request.critic.model_settings,
        capabilities=[Caching()],
        name="antibody_critic",
    )

    call = BudgetedCall(
        role=AgentRole.CRITIC,
        prompt=render_review_request(request.case_file, request.patch),
        prices=request.critic.prices,
        budget=request.budget,
        dependencies=None,
    )

    run = await run_with_budget(agent, call)

    return run.output
