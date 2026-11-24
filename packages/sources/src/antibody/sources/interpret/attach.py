from antibody.contracts.finding.schema import Finding, Interpretation


def attach_interpretation(
    finding: Finding | None, interpretation: Interpretation | None
) -> Finding | None:
    """Give a finding the interpretation its parser extracted.

    Args:
        finding: A parsed finding, or None when the parser dropped the comment.
        interpretation: What the markers say, or None when they say nothing.

    Returns:
        The finding with the interpretation set, unchanged when there is none.
    """
    if finding is None or interpretation is None:
        return finding

    return finding.model_copy(update={"interpretation": interpretation})
