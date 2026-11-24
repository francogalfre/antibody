from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import trim_body
from antibody.sources.candidate.schema import Candidate
from antibody.sources.ci.interpret import interpret_check_failure_body
from antibody.sources.finding.build import build_finding
from antibody.sources.interpret.attach import attach_interpretation


def parse_check_failure(candidate: Candidate, repository: str) -> Finding | None:
    """Turn a failed check annotation into a finding.

    Log text is kept as written, so tracebacks and compiler output are not stripped.

    Args:
        candidate: A candidate built from a failed check run.
        repository: The repository as `owner/name`.

    Returns:
        The finding, interpreted when the annotation names a rule, or None when the
        failure has no text.
    """
    body = trim_body(candidate.body)
    finding = build_finding(candidate, repository, FindingSource.CI, body)

    return attach_interpretation(finding, interpret_check_failure_body(body))
