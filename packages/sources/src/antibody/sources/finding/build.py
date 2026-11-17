from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.candidate.schema import Candidate
from antibody.sources.fingerprint.compute import compute_finding_id

MINIMUM_LINE_NUMBER = 1


def build_finding(
    candidate: Candidate, repository: str, source: FindingSource, body: str
) -> Finding | None:
    """Build a finding from a candidate and its cleaned body.

    Args:
        candidate: The candidate the text came from.
        repository: The repository as `owner/name`.
        source: The source that produced the text.
        body: The cleaned complaint.

    Returns:
        The finding, or None when the body is empty.
    """
    if not body:
        return None

    has_line = candidate.line is not None and candidate.line >= MINIMUM_LINE_NUMBER

    return Finding(
        id=compute_finding_id(repository, candidate.id),
        source=source,
        origin=candidate.origin,
        repository=repository,
        pull_request_number=candidate.pull_request_number,
        author_login=candidate.author_login,
        body=body,
        path=candidate.path,
        line=candidate.line if has_line else None,
        url=candidate.url,
        created_at=candidate.created_at,
    )
