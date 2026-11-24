from antibody.contracts.finding.schema import Finding


def is_interpretation_complete(finding: Finding) -> bool:
    """Tell whether a finding can skip the reader.

    Args:
        finding: A finding straight from its parser.

    Returns:
        True when the parser already extracted the problem and the severity from
        machine-readable markers, so the reader would only repeat them.
    """
    return finding.interpretation is not None
