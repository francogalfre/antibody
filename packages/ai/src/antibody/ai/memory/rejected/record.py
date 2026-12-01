from antibody.ai.memory.file.edit import append_section_lines, remove_section_lines
from antibody.ai.memory.file.limits import MAXIMUM_LINES_PER_SECTION
from antibody.ai.memory.file.schema import SectionEdit
from antibody.ai.memory.rejected.defaults import LINE_SEPARATOR, MAXIMUM_REASON_LENGTH_IN_CHARACTERS
from antibody.ai.memory.rejected.schema import RejectedProposal
from antibody.ai.memory.rejected.topic import extract_topic
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile


def build_rejection_line(proposal: RejectedProposal) -> str:
    """Write the memory line for a rejected proposal.

    Args:
        proposal: The closed pull request title and the reason, in Antibody's own words.

    Returns:
        One line with the topic and the shortened reason.
    """
    reason = " ".join(proposal.reason.split())[:MAXIMUM_REASON_LENGTH_IN_CHARACTERS].rstrip()

    return f"{extract_topic(proposal.pull_request_title)}{LINE_SEPARATOR}{reason}"


def make_room_for_rejection(memory: MemoryFile) -> MemoryFile:
    """Drop the oldest rejected line when the section is full.

    Args:
        memory: Current memory file.

    Returns:
        The memory with at least one free line in the Rejected proposals section.
    """
    lines = next(
        section.lines for section in memory.sections if section.name == MemorySectionName.REJECTED
    )

    if len(lines) < MAXIMUM_LINES_PER_SECTION[MemorySectionName.REJECTED]:
        return memory

    oldest = SectionEdit(
        section_name=MemorySectionName.REJECTED, lines=(lines[0],), comment_bodies=()
    )

    return remove_section_lines(memory, oldest)


def record_rejected_proposal(memory: MemoryFile, proposal: RejectedProposal) -> MemoryFile:
    """Add a rejected proposal to the Rejected proposals section, within its budget.

    Args:
        memory: Current memory file.
        proposal: The closed pull request title, the reason and the comments to guard against.

    Returns:
        A new memory file. The oldest rejected line is dropped when the section is full.

    Raises:
        MemoryVerbatimCopyError: When the line copies comment text.
        MemoryTotalOverBudgetError: When the file would exceed the total budget.
    """
    edit = SectionEdit(
        section_name=MemorySectionName.REJECTED,
        lines=(build_rejection_line(proposal),),
        comment_bodies=proposal.comment_bodies,
    )

    return append_section_lines(make_room_for_rejection(memory), edit)
