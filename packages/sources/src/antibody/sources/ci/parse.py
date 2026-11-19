from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import trim_body
from antibody.sources.candidate.schema import Candidate
from antibody.sources.finding.build import build_finding


def parse_check_failure(candidate: Candidate, repository: str) -> Finding | None:
    """Turn a failed check annotation into a finding.

    Log text is kept as written, so tracebacks and compiler output are not stripped.

    Args:
        candidate: A candidate built from a failed check run.
        repository: The repository as `owner/name`.

    Returns:
        The finding, or None when the failure has no text.
    """
    return build_finding(candidate, repository, FindingSource.CI, trim_body(candidate.body))
