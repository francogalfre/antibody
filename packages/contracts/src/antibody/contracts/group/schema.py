"""Model for findings that repeat across pull requests."""

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding


class Group(ContractModel):
    """Findings that describe the same recurring problem."""

    id: str
    fingerprint: str
    label: str
    findings: tuple[Finding, ...] = Field(min_length=1)
    pull_request_count: int = Field(ge=1)
