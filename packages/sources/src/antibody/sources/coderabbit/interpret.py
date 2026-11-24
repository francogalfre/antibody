from antibody.contracts.finding.schema import Interpretation
from antibody.sources.coderabbit.patterns import (
    HEADLINE_PATTERN,
    HIDDEN_MARKUP_PATTERN,
    SEVERITY_LABEL_PATTERN,
)
from antibody.sources.coderabbit.severity import CODERABBIT_SEVERITIES
from antibody.sources.interpret.problem import build_problem


def interpret_coderabbit_body(raw_body: str) -> Interpretation | None:
    """Read the severity label and the bold headline of an inline CodeRabbit comment.

    Args:
        raw_body: The comment body before boilerplate is stripped.

    Returns:
        The interpretation, or None when the label or the headline is missing.
    """
    visible = HIDDEN_MARKUP_PATTERN.sub("", raw_body)
    lines = [line.strip() for line in visible.splitlines() if line.strip()]

    if not lines:
        return None

    severity_match = SEVERITY_LABEL_PATTERN.search(lines[0])

    if severity_match is None:
        return None

    headline_match = next(
        (match for line in lines[1:] if (match := HEADLINE_PATTERN.match(line))), None
    )

    if headline_match is None:
        return None

    problem = build_problem(headline_match.group(1))

    if problem is None:
        return None

    return Interpretation(
        problem=problem,
        severity=CODERABBIT_SEVERITIES[severity_match.group(1).lower()],
        suggested_layer=None,
    )
