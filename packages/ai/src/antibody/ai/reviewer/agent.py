from pydantic_ai import Agent
from pydantic_ai.capabilities import Caching

from antibody.ai.budget.call import run_with_budget
from antibody.ai.budget.schema import BudgetedCall
from antibody.ai.models.enums import AgentRole
from antibody.ai.reviewer.paths import PROMPT_PATH
from antibody.ai.reviewer.render import render_review_request
from antibody.ai.reviewer.schema import ReviewRequest, ReviewVerdict


async def review_patch(request: ReviewRequest) -> ReviewVerdict:
    """Ask the reviewer to approve or reject a proposed patch.

    Args:
        request: The patch, its case file, the reviewer model and the run budget.

    Returns:
        The reviewer verdict with its reasons.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the review.
        ModelBehaviorError: When the reviewer cannot produce a valid verdict.
    """
    agent = Agent(
        request.reviewer.model,
        output_type=ReviewVerdict,
        instructions=PROMPT_PATH.read_text(encoding="utf-8"),
        model_settings=request.reviewer.model_settings,
        capabilities=[Caching()],
        name="antibody_reviewer",
    )

    call = BudgetedCall(
        role=AgentRole.REVIEWER,
        prompt=render_review_request(request.case_file, request.patch),
        prices=request.reviewer.prices,
        budget=request.budget,
        dependencies=None,
    )

    run = await run_with_budget(agent, call)

    return run.output
