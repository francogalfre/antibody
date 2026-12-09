import structlog
from pydantic_ai import Agent
from pydantic_ai.capabilities import Caching
from pydantic_ai.exceptions import ModelAPIError

from antibody.ai.reviewer.decision import review_with_decision_model
from antibody.ai.reviewer.messages import REVIEW_RETRY_NUDGE
from antibody.ai.reviewer.paths import PROMPT_PATH
from antibody.ai.reviewer.render import render_review_request
from antibody.ai.reviewer.schema import ReviewRequest, ReviewVerdict
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.estimate import estimate_review_cost_in_dollars
from antibody.ai.shared.budget.exceptions import ModelBehaviorError
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.safety.dash import remove_em_dashes

logger = structlog.get_logger()


async def run_language_review(request: ReviewRequest, prompt: str) -> ReviewVerdict:
    """Run the reviewer language model once on a prompt and charge its cost.

    Args:
        request: The patch, its case file, the reviewer model and the run budget.
        prompt: The review message to send.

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
        prompt=prompt,
        prices=request.reviewer.prices,
        budget=request.budget,
        dependencies=None,
        estimated_cost_in_dollars=estimate_review_cost_in_dollars(prompt, request.reviewer.prices),
    )

    run = await run_with_budget(agent, call)

    return ReviewVerdict(
        is_approved=run.output.is_approved,
        reasons=tuple(remove_em_dashes(reason) for reason in run.output.reasons),
    )


async def review_with_language_model(request: ReviewRequest) -> ReviewVerdict:
    """Review a patch with the reviewer language model, a different family from the engineer.

    A reply that cannot be parsed is asked for once more with a short nudge.

    Args:
        request: The patch, its case file, the reviewer model and the run budget.

    Returns:
        The reviewer verdict with its reasons.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the review.
        ModelBehaviorError: When the reviewer cannot produce a valid verdict twice.
    """
    prompt = render_review_request(request.case_file, request.patch, request.cited_files)

    try:
        return await run_language_review(request, prompt)

    except ModelBehaviorError:
        logger.warning("reviewer.unparsable_reply_retried")

    return await run_language_review(request, f"{prompt}\n\n{REVIEW_RETRY_NUDGE}")


async def review_patch(request: ReviewRequest) -> ReviewVerdict:
    """Approve or reject a patch, on the decision model when one is configured.

    The decision model is cheap and fast but weak on adversarial text, so it answers fixed
    questions only. When its service fails, the language model reviewer takes over.

    Args:
        request: The patch, its case file, the models and the run budget.

    Returns:
        The reviewer verdict with its reasons.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the review.
        ModelBehaviorError: When the reviewer cannot produce a valid verdict.
    """
    if request.decision is None:
        return await review_with_language_model(request)

    try:
        return await review_with_decision_model(request, request.decision)

    except ModelAPIError as error:
        logger.warning("reviewer.decision_model_unavailable", reason=error.message)

    return await review_with_language_model(request)
