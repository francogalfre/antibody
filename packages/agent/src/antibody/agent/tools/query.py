from antibody.agent.tools.limits import SKILL_QUERY_MAXIMUM_LENGTH_IN_CHARACTERS
from antibody.agent.tools.patterns import SKILL_QUERY_FORBIDDEN_CHARACTERS


def normalize_skill_query(query: str) -> str:
    """Reduce a model-written query to a few plain words before it leaves the process.

    Args:
        query: The text the model wants to search for.

    Returns:
        Lowercase letters, digits, hyphens and single spaces, at most 64 characters.
    """
    lowered = SKILL_QUERY_FORBIDDEN_CHARACTERS.sub("", query.lower())

    collapsed = " ".join(lowered.split())

    return collapsed[:SKILL_QUERY_MAXIMUM_LENGTH_IN_CHARACTERS].strip()
