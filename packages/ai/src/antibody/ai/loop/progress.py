from antibody.ai.engineer.schema import Proposal


def is_proposal_unchanged(previous_proposal: Proposal, new_proposal: Proposal) -> bool:
    """Tell whether a revision proposes exactly what the last proposal did.

    Args:
        previous_proposal: The proposal that was sent back.
        new_proposal: The proposal that answered the feedback.

    Returns:
        True when nothing changed, so another round cannot make progress.
    """
    return previous_proposal.output == new_proposal.output
