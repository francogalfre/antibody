from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.candidate.schema import Candidate
from antibody.sources.dispatch.registry import PARSERS
from antibody.sources.evidence.excerpt import attach_code_excerpt
from antibody.sources.identify.classify import classify_source
from antibody.sources.relationship.filter import is_author_ignored, is_author_unrelated


def parse_candidate(
    candidate: Candidate, repository: str, configuration: AntibodyConfiguration
) -> Finding | None:
    """Parse one candidate with the parser of its source.

    Args:
        candidate: A candidate built from raw GitHub data.
        repository: The repository as `owner/name`.
        configuration: The Antibody configuration.

    Returns:
        The finding, or None when the source is disabled, the author is ignored or
        unrelated to the repository, or the text is not a complaint.
    """
    source = classify_source(candidate)

    if source not in configuration.sources:
        return None

    if is_author_ignored(candidate, configuration.ignored_authors):
        return None

    if source is FindingSource.HUMAN and is_author_unrelated(candidate):
        return None

    finding = PARSERS[source](candidate, repository)

    return attach_code_excerpt(finding, candidate.diff_hunk)


def parse_candidates(
    candidates: tuple[Candidate, ...], repository: str, configuration: AntibodyConfiguration
) -> tuple[Finding, ...]:
    """Parse every candidate and keep the findings.

    Args:
        candidates: Candidates from every collected kind.
        repository: The repository as `owner/name`.
        configuration: The Antibody configuration.

    Returns:
        The findings, in the order of the candidates.
    """
    findings = (parse_candidate(candidate, repository, configuration) for candidate in candidates)
    return tuple(finding for finding in findings if finding is not None)
