from antibody.contracts.finding.schema import Finding
from antibody.contracts.state.schema import RememberedFinding


def remember_findings(findings: tuple[Finding, ...]) -> tuple[RememberedFinding, ...]:
    """Keep the reader's words for each interpreted finding, never the comment body.

    Args:
        findings: Findings of this run.

    Returns:
        One remembered finding per finding that has an interpretation.
    """
    return tuple(
        RememberedFinding(
            id=finding.id,
            source=finding.source,
            pull_request_number=finding.pull_request_number,
            url=finding.url,
            problem=finding.interpretation.problem,
            severity=finding.interpretation.severity,
            created_at=finding.created_at,
        )
        for finding in findings
        if finding.interpretation is not None
    )
