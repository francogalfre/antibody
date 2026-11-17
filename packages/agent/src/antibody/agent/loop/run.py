from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.critic.review import review_patch
from antibody.agent.critic.schema import ReviewRequest
from antibody.agent.errors.exceptions import BudgetExhaustedError, ModelBehaviorError
from antibody.agent.loop.limits import MAXIMUM_REVISIONS_PER_GROUP
from antibody.agent.loop.propose import request_proposal
from antibody.agent.loop.reasons import FORBIDDEN_PATH_DROP_REASON, MODEL_BEHAVIOR_REASON
from antibody.agent.loop.schema import GroupRunInput, Proposal, ProposalRequest
from antibody.agent.outcome.schema import (
    BudgetExceeded,
    GroupOutcome,
    NoChangeNeeded,
    PatchDropped,
    PatchReady,
)
from antibody.agent.prompt.render import render_case_file, render_revision_feedback
from antibody.agent.tools.schema import PathPolicy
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


def are_all_paths_writable(path_policy: PathPolicy, patch: Patch) -> bool:
    """Check every patch file path against the write allowlist.

    Args:
        path_policy: The injected write allowlist.
        patch: The approved patch.

    Returns:
        True when every file path is writable.
    """
    return all(path_policy.is_path_writable(file.path) for file in patch.files)


async def judge_proposal(run_input: GroupRunInput, proposal: Proposal) -> GroupOutcome:
    """Have the critic review a proposal.

    Args:
        run_input: The group run wiring.
        proposal: What the proposing agent returned.

    Returns:
        The proposal when it needs no review or is approved, or a drop with the reasons.
    """
    if isinstance(proposal.output, NoChangeNeeded):
        return proposal.output

    verdict = await review_patch(
        ReviewRequest(
            case_file=run_input.dependencies.case_file,
            patch=proposal.output,
            critic=run_input.critic,
            budget=run_input.budget,
        )
    )

    if not verdict.is_approved:
        return PatchDropped(reasons=verdict.reasons)

    if not are_all_paths_writable(run_input.dependencies.path_policy, proposal.output):
        return PatchDropped(reasons=(FORBIDDEN_PATH_DROP_REASON,))

    return PatchReady(patch=proposal.output)


async def decide_group(run_input: GroupRunInput) -> GroupOutcome:
    """Propose, review and revise at most once.

    Args:
        run_input: The group run wiring.

    Returns:
        The final outcome for the group.
    """
    case_prompt = render_case_file(run_input.dependencies.case_file)

    proposal = await request_proposal(ProposalRequest(run_input, case_prompt, ()))
    outcome = await judge_proposal(run_input, proposal)

    for _ in range(MAXIMUM_REVISIONS_PER_GROUP):
        if not isinstance(outcome, PatchDropped):
            break

        feedback = render_revision_feedback(outcome.reasons)
        proposal = await request_proposal(ProposalRequest(run_input, feedback, proposal.messages))
        outcome = await judge_proposal(run_input, proposal)

    return outcome


async def handle_group(run_input: GroupRunInput) -> GroupOutcome:
    """Turn one case file into a typed outcome, within the run budget.

    Args:
        run_input: The case file dependencies, the models and the budget.

    Returns:
        A ready patch, a no-change outcome, a dropped patch or a budget stop.
    """
    try:
        return await decide_group(run_input)

    except BudgetExhaustedError:
        return describe_exhausted_budget(run_input.budget)

    except ModelBehaviorError:
        return PatchDropped(reasons=(MODEL_BEHAVIOR_REASON,))
