from pydantic import AwareDatetime, Field

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.base.model import ContractModel
from antibody.contracts.diagnosis.limits import TOP_PROBLEMS_MAX_COUNT


class DiagnosedProblem(ContractModel):
    label: str
    group_fingerprint: str
    finding_count: int = Field(ge=1)
    pull_request_count: int = Field(ge=1)
    evidence_urls: tuple[str, ...] = Field(min_length=1)


class Diagnosis(ContractModel):
    audit: HarnessAudit
    top_problems: tuple[DiagnosedProblem, ...] = Field(max_length=TOP_PROBLEMS_MAX_COUNT)
    lookback_in_days: int = Field(ge=1)
    generated_at: AwareDatetime
