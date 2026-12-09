from pydantic_ai import Agent
from pydantic_ai.models.decision import DecisionModelSettings

from antibody.ai.reviewer.checklist import build_verdict_from_checklist
from antibody.ai.reviewer.limits import REVIEW_BOOLEAN_THRESHOLD
from antibody.ai.reviewer.questions import REVIEW_FRAMING
from antibody.ai.reviewer.render import render_review_request
from antibody.ai.reviewer.schema import ReviewChecklist, ReviewRequest, ReviewVerdict
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.estimate import estimate_review_cost_in_dollars
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.models.schema import ModelAssignment


def build_decision_reviewer(decision: ModelAssignment) -> Agent[None, ReviewChecklist]:
    """Create the reviewer that answers one yes or no question per checklist item.

    Args:
        decision: The decision model assignment.

    Returns:
        An agent whose output fields are the questions. It writes no text.
    """
    return Agent(
        decision.model,
        output_type=ReviewChecklist,
        instructions=REVIEW_FRAMING,
        model_settings=DecisionModelSettings(decision_boolean_threshold=REVIEW_BOOLEAN_THRESHOLD),
        name="antibody_reviewer_decision",
    )


async def review_with_decision_model(
    request: ReviewRequest, decision: ModelAssignment
) -> ReviewVerdict:
    """Review a patch with a decision model.

    Args:
        request: The patch, its case file and the run budget.
        decision: The decision model assignment.

    Returns:
        The verdict, with fixed sentences as reasons.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the review.
        ModelBehaviorError: When the decision model cannot produce a valid answer.
    """
    prompt = render_review_request(request.case_file, request.patch, request.cited_files)

    call = BudgetedCall(
        role=AgentRole.REVIEWER,
        prompt=prompt,
        prices=decision.prices,
        budget=request.budget,
        dependencies=None,
        estimated_cost_in_dollars=estimate_review_cost_in_dollars(prompt, decision.prices),
    )

    run = await run_with_budget(build_decision_reviewer(decision), call)

    return build_verdict_from_checklist(run.output)
