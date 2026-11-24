from collections.abc import Sequence

from antibody.contracts.finding.schema import Finding


def keep_most_recent_findings(
    findings: Sequence[Finding], maximum_findings: int
) -> Sequence[Finding]:
    """Cap the findings that reach clustering, which grows with the square of their number.

    Args:
        findings: The findings of the collection window.
        maximum_findings: How many findings may be grouped.

    Returns:
        The findings untouched when they fit, otherwise the most recent ones.
    """
    if len(findings) <= maximum_findings:
        return findings

    newest_first = sorted(findings, key=lambda finding: finding.created_at, reverse=True)

    return newest_first[:maximum_findings]
