from antibody.ai.memory.rejected.topic import extract_topic, normalize_topic
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile


def was_topic_rejected(memory: MemoryFile, pull_request_title: str) -> bool:
    """Tell whether a proposal on this topic was rejected before.

    Args:
        memory: Current memory file.
        pull_request_title: The title the engineer wants to propose.

    Returns:
        True when a line of the Rejected proposals section covers the same topic.
    """
    topic = normalize_topic(extract_topic(pull_request_title))

    if not topic:
        return False

    return any(
        topic in normalize_topic(line)
        for section in memory.sections
        if section.name == MemorySectionName.REJECTED
        for line in section.lines
    )
