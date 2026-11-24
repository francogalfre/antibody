from dataclasses import dataclass

from antibody.contracts.finding.schema import Finding


@dataclass(frozen=True)
class FindingsCollection:
    findings: tuple[Finding, ...]
    ignored_author_count: int
