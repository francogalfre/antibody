from dataclasses import dataclass

from antibody.contracts.finding.schema import Finding


@dataclass(frozen=True)
class FindingsCollection:
    findings: tuple[Finding, ...]
    ignored_author_count: int


@dataclass(frozen=True)
class AuthorshipReading:
    findings: tuple[Finding, ...]
    changed_paths_by_pull_request: dict[int, tuple[str, ...]]
