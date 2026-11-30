from antibody.contracts.finding.schema import Interpretation
from antibody.sources.greptile.categories import GREPTILE_LAYERS, GREPTILE_SEVERITIES
from antibody.sources.greptile.patterns import CATEGORY_CAPTURE_PATTERN
from antibody.sources.interpret.problem import build_problem


def interpret_greptile_body(raw_body: str, cleaned_body: str) -> Interpretation | None:
    """Read the category prefix of an inline Greptile comment and its first sentence.

    Args:
        raw_body: The comment body with its `**category:**` prefix.
        cleaned_body: The same body after boilerplate and the prefix are removed.

    Returns:
        The interpretation, or None when the comment has no category prefix.
    """
    category_match = CATEGORY_CAPTURE_PATTERN.match(raw_body.lstrip())

    if category_match is None:
        return None

    problem = build_problem(cleaned_body)

    if problem is None:
        return None

    category = category_match.group(1).lower()

    return Interpretation(
        problem=problem,
        severity=GREPTILE_SEVERITIES[category],
        suggested_layer=GREPTILE_LAYERS.get(category),
    )
