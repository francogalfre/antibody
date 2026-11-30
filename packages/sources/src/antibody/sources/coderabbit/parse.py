from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import strip_boilerplate
from antibody.sources.candidate.schema import Candidate
from antibody.sources.coderabbit.interpret import interpret_coderabbit_body
from antibody.sources.coderabbit.patterns import ALSO_APPLIES_PATTERN
from antibody.sources.finding.build import build_finding
from antibody.sources.interpret.attach import attach_interpretation


def parse_coderabbit_comment(candidate: Candidate, repository: str) -> Finding | None:
    """Turn an inline CodeRabbit comment into a finding.

    Walkthroughs, summaries and review wrappers are not findings, so only review
    thread comments are parsed.

    Args:
        candidate: A candidate written by CodeRabbit.
        repository: The repository as `owner/name`.

    Returns:
        The finding with the interpretation its markers give, or None when the comment is
        not an inline complaint.
    """
    if candidate.origin is not FindingOrigin.REVIEW_THREAD:
        return None

    body = strip_boilerplate(ALSO_APPLIES_PATTERN.sub("", candidate.body))

    finding = build_finding(candidate, repository, FindingSource.CODERABBIT, body)

    return attach_interpretation(finding, interpret_coderabbit_body(candidate.body))
