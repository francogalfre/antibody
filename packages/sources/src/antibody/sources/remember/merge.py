from datetime import timedelta

from antibody.contracts.finding.schema import Finding
from antibody.sources.remember.restore import restore_finding
from antibody.sources.remember.schema import MergeRequest


def merge_remembered_findings(request: MergeRequest) -> tuple[Finding, ...]:
    """Add findings remembered from earlier runs to the findings of this run.

    Args:
        request: New findings, state findings, repository, lookback window and the current time.

    Returns:
        The new findings plus the remembered ones inside the lookback window that are not
        already among the new findings.
    """
    window_start = request.now - timedelta(days=request.lookback_in_days)
    known_ids = {finding.id for finding in request.findings}

    restored = tuple(
        restore_finding(remembered, request.repository)
        for remembered in request.remembered_findings
        if remembered.created_at >= window_start and remembered.id not in known_ids
    )

    return request.findings + restored
