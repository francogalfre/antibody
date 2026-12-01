from antibody.action.steps.agent.limits import REJECTED_PULL_REQUEST_REASON
from antibody.ai.memory.file.errors import MemoryTotalOverBudgetError
from antibody.ai.memory.rejected.check import was_topic_rejected
from antibody.ai.memory.rejected.record import record_rejected_proposal
from antibody.ai.memory.rejected.schema import RejectedProposal
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.state.schema import MergedPullRequest, StateFile
from antibody.sources.measure.merge import apply_merge_dates


def record_rejected_titles(memory: MemoryFile, titles: tuple[str, ...]) -> MemoryFile:
    """Record each pull request closed without a merge as a rejected topic, once.

    Args:
        memory: The memory file read from the repository.
        titles: Titles of the Antibody pull requests closed without a merge.

    Returns:
        The memory with one Rejected proposals line per new topic. Recording stops quietly
        when the file reaches its total budget, since a lost line only costs a repeat proposal.
    """
    recorded = memory

    for title in titles:
        if was_topic_rejected(recorded, title):
            continue

        proposal = RejectedProposal(pull_request_title=title, reason=REJECTED_PULL_REQUEST_REASON)

        try:
            recorded = record_rejected_proposal(recorded, proposal)

        except MemoryTotalOverBudgetError:
            return recorded

    return recorded


def apply_merged_pull_requests(
    state: StateFile, merges: tuple[MergedPullRequest, ...]
) -> StateFile:
    """Set the merge date on the tracked rules whose pull request was merged."""
    rules = apply_merge_dates(state.tracked_rules, merges)

    return state.model_copy(update={"tracked_rules": rules})
