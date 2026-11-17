from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import strip_boilerplate
from antibody.sources.candidate.schema import Candidate
from antibody.sources.copilot.patterns import SUGGESTION_BLOCK_PATTERN
from antibody.sources.finding.build import build_finding


def parse_copilot_comment(candidate: Candidate, repository: str) -> Finding | None:
    """Turn an inline Copilot review comment into a finding.

    The review overview is not a finding, so only review thread comments are parsed.
    The suggested code block is dropped because the sentence before it is the complaint.

    Args:
        candidate: A candidate written by Copilot.
        repository: The repository as `owner/name`.

    Returns:
        The finding, or None when the comment is not an inline complaint.
    """
    if candidate.origin is not FindingOrigin.REVIEW_THREAD:
        return None

    body = strip_boilerplate(SUGGESTION_BLOCK_PATTERN.sub("", candidate.body))

    return build_finding(candidate, repository, FindingSource.COPILOT, body)
