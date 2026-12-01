from antibody.ai.engineer.research.limits import (
    PACKAGE_NAME_MAX_CHARACTERS,
    RESEARCH_CALLS_MAX_COUNT,
    TOPIC_MAX_CHARACTERS,
    VERSION_MAX_CHARACTERS,
)
from antibody.ai.engineer.research.messages import (
    INVALID_PACKAGE_NAME_REASON,
    INVALID_TOPIC_REASON,
    RESEARCH_CAP_REASON,
    UNKNOWN_DEPENDENCY_REASON,
)
from antibody.ai.engineer.research.patterns import (
    PACKAGE_NAME_PATTERN,
    TOPIC_PATTERN,
    VERSION_PATTERN,
)
from antibody.ai.engineer.research.schema import ResearchUsage


def is_topic_valid(topic: str) -> bool:
    """Tell whether a topic is short and made of safe characters only.

    Args:
        topic: The topic the engineer asked about.

    Returns:
        True when it is 1 to 100 characters of letters, digits, spaces and - _ . only.
    """
    return 0 < len(topic) <= TOPIC_MAX_CHARACTERS and TOPIC_PATTERN.match(topic) is not None


def is_version_valid(version: str) -> bool:
    """Tell whether a version string from a registry is short and made of safe characters.

    Args:
        version: The version a registry answered with.

    Returns:
        True when it can be quoted safely.
    """
    return 0 < len(version) <= VERSION_MAX_CHARACTERS and VERSION_PATTERN.match(version) is not None


def find_name_refusal(dependency_names: frozenset[str], name: str) -> str | None:
    """Find the reason a name cannot be looked up.

    Args:
        dependency_names: Dependency names from the repository manifests.
        name: The library or package name the engineer asked about.

    Returns:
        The refusal, or None when the name is a known dependency of a valid shape.
    """
    if len(name) > PACKAGE_NAME_MAX_CHARACTERS or PACKAGE_NAME_PATTERN.match(name) is None:
        return INVALID_PACKAGE_NAME_REASON

    known_names = {dependency.lower() for dependency in dependency_names}

    if name.lower() not in known_names:
        return UNKNOWN_DEPENDENCY_REASON

    return None


def find_topic_refusal(topic: str) -> str | None:
    """Find the reason a topic cannot be used.

    Args:
        topic: The topic the engineer asked about.

    Returns:
        The refusal, or None when the topic is valid.
    """
    return None if is_topic_valid(topic) else INVALID_TOPIC_REASON


def consume_research_call(usage: ResearchUsage) -> str | None:
    """Count one lookup against the cap of the run.

    Args:
        usage: The lookups made so far.

    Returns:
        The refusal when the cap is reached, otherwise None after counting the call.
    """
    if usage.calls_made >= RESEARCH_CALLS_MAX_COUNT:
        return RESEARCH_CAP_REASON

    usage.calls_made += 1

    return None
