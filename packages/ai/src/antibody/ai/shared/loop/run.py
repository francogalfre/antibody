import structlog

from antibody.ai.engineer.agent import run_engineer
from antibody.ai.engineer.case import render_case_file
from antibody.ai.engineer.schema import EngineerRequest, Proposal
from antibody.ai.reviewer.agent import review_patch
from antibody.ai.reviewer.cited import read_cited_files
from antibody.ai.reviewer.schema import ReviewRequest, ReviewVerdict
from antibody.ai.shared.budget.exceptions import (
    BudgetExhaustedError,
    ModelBehaviorError,
    RunTimeExpiredError,
)
from antibody.ai.shared.budget.log import log_budget_exhausted
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.clock.create import has_time_expired
from antibody.ai.shared.loop.feedback import render_revision_feedback
from antibody.ai.shared.loop.limits import MAXIMUM_REVISIONS_PER_CASE
from antibody.ai.shared.loop.progress import is_outcome_revisable, is_proposal_unchanged
from antibody.ai.shared.loop.reasons import (
    BUDGET_BEFORE_REVIEW_REASON,
    MODEL_BEHAVIOR_REASON,
    TIME_EXPIRED_REASON,
    TIME_EXPIRED_UNREVIEWED_REASON,
)
from antibody.ai.shared.loop.recheck import recheck_patch
from antibody.ai.shared.loop.route import select_engineer_assignment
from antibody.ai.shared.loop.schema import (
    BudgetExceeded,
    CaseOutcome,
    CaseRunInput,
    NoChangeNeeded,
    PatchDropped,
)
from antibody.ai.shared.models.enums import AgentRole
from antibody.contracts.patch.schema import Patch

logger = structlog.get_logger()


def describe_exhausted_budget(budget: SequentialBudget) -> BudgetExceeded:
    """Build the outcome that reports a stopped run.

    Args:
        budget: The run budget.

    Returns:
        The typed budget-exceeded outcome.
    """
    log_budget_exhausted(budget)

    return BudgetExceeded(
        spent_in_dollars=budget.spent_in_dollars, limit_in_dollars=budget.limit_in_dollars
    )


async def review_proposal(run_input: CaseRunInput, patch: Patch) -> ReviewVerdict:
    """Ask the reviewer about a patch that already passed the deterministic checks.

    Args:
        run_input: The case run wiring.
        patch: The patch to review.

    Returns:
        The reviewer verdict.
    """
    case_file = run_input.dependencies.case_file
    cited_files = read_cited_files(run_input.dependencies.repository_reader, case_file.group)

    return await review_patch(
        ReviewRequest(
            case_file=case_file,
            patch=patch,
            reviewer=run_input.roles.reviewer,
            budget=run_input.budget,
            decision=run_input.roles.decision,
            cited_files=cited_files,
        )
    )


async def review_or_drop(run_input: CaseRunInput, patch: Patch) -> ReviewVerdict | PatchDropped:
    """Ask the reviewer when time and budget allow, otherwise describe why the patch is dropped.

    Args:
        run_input: The case run wiring.
        patch: The patch that passed the deterministic checks.

    Returns:
        The verdict, or the drop that keeps the patch for inspection.
    """
    if has_time_expired(run_input.deadline):
        return PatchDropped(reasons=(TIME_EXPIRED_UNREVIEWED_REASON,), unpublished_patch=patch)

    try:
        return await review_proposal(run_input, patch)

    except BudgetExhaustedError:
        log_budget_exhausted(run_input.budget, AgentRole.REVIEWER)

        return PatchDropped(reasons=(BUDGET_BEFORE_REVIEW_REASON,), unpublished_patch=patch)

    except ModelBehaviorError:
        return PatchDropped(reasons=(MODEL_BEHAVIOR_REASON,), unpublished_patch=patch)


async def judge_proposal(run_input: CaseRunInput, proposal: Proposal) -> CaseOutcome:
    """Check a proposal with code first, then have the reviewer review it.

    Args:
        run_input: The case run wiring.
        proposal: What the engineer returned.

    Returns:
        The proposal when it needs no review or is approved, or a drop with the reasons.
    """
    if isinstance(proposal.output, NoChangeNeeded):
        return proposal.output

    checked = recheck_patch(run_input, proposal.output)

    if isinstance(checked, PatchDropped):
        return checked

    verdict = await review_or_drop(run_input, proposal.output)

    if isinstance(verdict, PatchDropped):
        return verdict

    if not verdict.is_approved:
        return PatchDropped(reasons=verdict.reasons, unpublished_patch=proposal.output)

    return checked


async def request_proposal(
    run_input: CaseRunInput, prompt: str, proposal: Proposal | None
) -> Proposal:
    """Run the engineer, continuing its conversation when it already ran.

    Args:
        run_input: The case run wiring.
        prompt: The case file or the reviewer feedback.
        proposal: The previous proposal, or None for the first run.

    Returns:
        The new proposal.
    """
    return await run_engineer(
        EngineerRequest(
            prompt=prompt,
            history=proposal.messages if proposal else (),
            dependencies=run_input.dependencies,
            engineer=select_engineer_assignment(run_input.roles, proposal),
            budget=run_input.budget,
            deadline=run_input.deadline,
            is_revision=proposal is not None,
        )
    )


async def decide_case(run_input: CaseRunInput) -> CaseOutcome:
    """Propose, check, review and revise until the patch is ready or no progress is made.

    Stops on approval, after the maximum revisions, when a revision repeats the last
    proposal, when the budget is gone or when the time limit of the run has passed.

    Args:
        run_input: The case run wiring.

    Returns:
        The final outcome for the case.
    """
    case_prompt = render_case_file(run_input.dependencies.case_file)

    proposal = await request_proposal(run_input, case_prompt, None)
    outcome = await judge_proposal(run_input, proposal)

    for _ in range(MAXIMUM_REVISIONS_PER_CASE):
        if not is_outcome_revisable(outcome) or has_time_expired(run_input.deadline):
            break

        feedback = render_revision_feedback(outcome.reasons)

        try:
            revised = await request_proposal(run_input, feedback, proposal)

        except (BudgetExhaustedError, RunTimeExpiredError):
            break

        if is_proposal_unchanged(proposal, revised):
            break

        proposal = revised
        outcome = await judge_proposal(run_input, proposal)

    return outcome


async def handle_case_file(run_input: CaseRunInput) -> CaseOutcome:
    """Turn one case file into a typed outcome, within the run budget.

    Args:
        run_input: The case file dependencies, the role models and the budget.

    Returns:
        A ready patch, a no-change outcome, a dropped patch or a budget stop.
    """
    try:
        outcome = await decide_case(run_input)

    except BudgetExhaustedError:
        return describe_exhausted_budget(run_input.budget)

    except ModelBehaviorError:
        outcome = PatchDropped(reasons=(MODEL_BEHAVIOR_REASON,))

    except RunTimeExpiredError:
        outcome = PatchDropped(reasons=(TIME_EXPIRED_REASON,))

    if isinstance(outcome, PatchDropped):
        logger.warning("loop.case_dropped", reasons=outcome.reasons)

    return outcome
