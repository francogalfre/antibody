from antibody.ai.budget.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.ai.budget.schema import SequentialBudget
from antibody.ai.engineer.agent import run_engineer
from antibody.ai.engineer.case import render_case_file
from antibody.ai.engineer.schema import EngineerRequest, Proposal
from antibody.ai.loop.feedback import render_revision_feedback
from antibody.ai.loop.limits import MAXIMUM_REVISIONS_PER_CASE
from antibody.ai.loop.reasons import (
    FORBIDDEN_PATH_DROP_REASON,
    MODEL_BEHAVIOR_REASON,
    TIER_MISMATCH_DROP_REASON,
)
from antibody.ai.loop.recheck import are_all_paths_publishable, is_patch_tier_correct
from antibody.ai.loop.schema import (
    BudgetExceeded,
    CaseOutcome,
    CaseRunInput,
    NoChangeNeeded,
    PatchDropped,
    PatchReady,
)
from antibody.ai.reviewer.agent import review_patch
from antibody.ai.reviewer.schema import ReviewRequest, ReviewVerdict
from antibody.contracts.patch.schema import Patch


def describe_exhausted_budget(budget: SequentialBudget) -> BudgetExceeded:
    """Build the outcome that reports a stopped run.

    Args:
        budget: The run budget.

    Returns:
        The typed budget-exceeded outcome.
    """
    return BudgetExceeded(
        spent_in_dollars=budget.spent_in_dollars, limit_in_dollars=budget.limit_in_dollars
    )


def recheck_patch(run_input: CaseRunInput, patch: Patch) -> CaseOutcome:
    """Check a patch against the allowlist and its tier once more.

    Args:
        run_input: The case run wiring.
        patch: The patch to check.

    Returns:
        The ready patch, or a drop when a path or the tier is not valid.
    """
    path_policy = run_input.dependencies.path_policy

    if not are_all_paths_publishable(path_policy, patch):
        return PatchDropped(reasons=(FORBIDDEN_PATH_DROP_REASON,))

    if not is_patch_tier_correct(path_policy, patch):
        return PatchDropped(reasons=(TIER_MISMATCH_DROP_REASON,))

    return PatchReady(patch=patch)


async def review_proposal(run_input: CaseRunInput, patch: Patch) -> ReviewVerdict:
    """Ask the reviewer about a patch that already passed the deterministic checks.

    Args:
        run_input: The case run wiring.
        patch: The patch to review.

    Returns:
        The reviewer verdict.
    """
    return await review_patch(
        ReviewRequest(
            case_file=run_input.dependencies.case_file,
            patch=patch,
            reviewer=run_input.roles.reviewer,
            budget=run_input.budget,
            decision=run_input.roles.decision,
        )
    )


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

    verdict = await review_proposal(run_input, proposal.output)

    if not verdict.is_approved:
        return PatchDropped(reasons=verdict.reasons)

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
            engineer=run_input.roles.engineer,
            budget=run_input.budget,
        )
    )


async def decide_case(run_input: CaseRunInput) -> CaseOutcome:
    """Propose, review and revise at most once.

    Args:
        run_input: The case run wiring.

    Returns:
        The final outcome for the case.
    """
    case_prompt = render_case_file(run_input.dependencies.case_file)

    proposal = await request_proposal(run_input, case_prompt, None)
    outcome = await judge_proposal(run_input, proposal)

    for _ in range(MAXIMUM_REVISIONS_PER_CASE):
        if not isinstance(outcome, PatchDropped):
            break

        feedback = render_revision_feedback(outcome.reasons)
        proposal = await request_proposal(run_input, feedback, proposal)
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
        return await decide_case(run_input)

    except BudgetExhaustedError:
        return describe_exhausted_budget(run_input.budget)

    except ModelBehaviorError:
        return PatchDropped(reasons=(MODEL_BEHAVIOR_REASON,))
