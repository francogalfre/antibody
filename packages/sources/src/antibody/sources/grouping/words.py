from antibody.contracts.finding.schema import Finding


def select_embedding_text(finding: Finding) -> str:
    """Pick the words that represent a finding when grouping.

    Args:
        finding: A finding, with or without the reader's interpretation.

    Returns:
        The interpreted problem when set, otherwise the cleaned body.
    """
    if finding.interpretation is not None:
        return finding.interpretation.problem

    return finding.body
