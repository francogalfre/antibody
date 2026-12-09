from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.enums import FailureCause


class HarnessCoverage(ContractModel):
    path: str
    similarity: float = Field(ge=0, le=1)
    is_enforced: bool


class Group(ContractModel):
    id: str
    fingerprint: str
    label: str
    findings: tuple[Finding, ...] = Field(min_length=1)
    pull_request_count: int = Field(ge=1)
    affected_directories: tuple[str, ...] = ()
    harness_coverage: tuple[HarnessCoverage, ...] = ()
    failure_cause_hint: FailureCause | None = None
    failure_cause_reason: str | None = None
