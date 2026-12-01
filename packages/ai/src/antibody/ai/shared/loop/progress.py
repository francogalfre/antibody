from typing import TypeGuard

from antibody.ai.engineer.schema import Proposal
from antibody.ai.shared.loop.reasons import UNREVISABLE_REASONS
from antibody.ai.shared.loop.schema import CaseOutcome, PatchDropped


def is_proposal_unchanged(previous_proposal: Proposal, new_proposal: Proposal) -> bool:
    """Tell whether a revision proposes exactly what the last proposal did.

    Args:
        previous_proposal: The proposal that was sent back.
        new_proposal: The proposal that answered the feedback.

    Returns:
        True when nothing changed, so another round cannot make progress.
    """
    return previous_proposal.output == new_proposal.output


def is_outcome_revisable(outcome: CaseOutcome) -> TypeGuard[PatchDropped]:
    """Tell whether sending the reasons back to the engineer can still help.

    Args:
        outcome: The outcome of the last proposal.

    Returns:
        True for a drop the engineer can fix, false for approval and for drops caused by the
        budget or by a model failure.
    """
    return isinstance(outcome, PatchDropped) and not set(outcome.reasons) & UNREVISABLE_REASONS
