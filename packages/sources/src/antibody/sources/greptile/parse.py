from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import strip_boilerplate
from antibody.sources.candidate.schema import Candidate
from antibody.sources.finding.build import build_finding
from antibody.sources.greptile.patterns import (
    CATEGORY_PREFIX_PATTERN,
    FIX_LINK_PATTERN,
    LEARNING_NOTE_PATTERN,
)


def parse_greptile_comment(candidate: Candidate, repository: str) -> Finding | None:
    """Turn an inline Greptile comment into a finding.

    Summaries and review wrappers are not findings, so only review thread comments
    are parsed.

    Args:
        candidate: A candidate written by Greptile.
        repository: The repository as `owner/name`.

    Returns:
        The finding, or None when the comment is not an inline complaint.
    """
    if candidate.origin is not FindingOrigin.REVIEW_THREAD:
        return None

    without_links = FIX_LINK_PATTERN.sub("", LEARNING_NOTE_PATTERN.sub("", candidate.body))
    cleaned = strip_boilerplate(without_links)
    body = CATEGORY_PREFIX_PATTERN.sub("", cleaned).strip()

    return build_finding(candidate, repository, FindingSource.GREPTILE, body)
