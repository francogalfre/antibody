from antibody.contracts.finding.schema import Interpretation
from antibody.sources.bugbot.patterns import (
    BUGBOT_MARKER_PATTERN,
    BUGBOT_SEVERITY_PATTERN,
    BUGBOT_TITLE_PATTERN,
)
from antibody.sources.bugbot.severity import BUGBOT_SEVERITIES
from antibody.sources.interpret.problem import build_problem


def interpret_bugbot_body(raw_body: str) -> Interpretation | None:
    """Read the title and the severity label of a Cursor Bugbot comment.

    Args:
        raw_body: The comment body of a review bot.

    Returns:
        The interpretation, or None when the comment is not a Bugbot report.
    """
    if BUGBOT_MARKER_PATTERN.search(raw_body) is None:
        return None

    severity_match = BUGBOT_SEVERITY_PATTERN.search(raw_body)
    title_match = BUGBOT_TITLE_PATTERN.search(raw_body)

    if severity_match is None or title_match is None:
        return None

    problem = build_problem(title_match.group(1))

    if problem is None:
        return None

    return Interpretation(
        problem=problem,
        severity=BUGBOT_SEVERITIES[severity_match.group(1).lower()],
        suggested_layer=None,
    )
