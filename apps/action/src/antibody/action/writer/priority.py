from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Finding

SEVERITY_RANK: dict[Severity, int] = {Severity.LOW: 0, Severity.MEDIUM: 1, Severity.HIGH: 2}


def rank_findings(findings: tuple[Finding, ...]) -> tuple[Finding, ...]:
    """Order findings by severity, then by the newest first."""
    return tuple(sorted(findings, key=is_more_important_than_key, reverse=True))


def is_more_important_than_key(finding: Finding) -> tuple[int, object]:
    """Build the sort key: interpreted severity first, then the creation time."""
    severity_rank = 0

    if finding.interpretation is not None:
        severity_rank = SEVERITY_RANK[finding.interpretation.severity]

    return (severity_rank, finding.created_at)
