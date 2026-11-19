from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import RememberedFinding
from antibody.contracts.trial.schema import TrialResult


class CollectedFindings(ContractModel):
    collected_until: AwareDatetime
    findings: tuple[Finding, ...]
    open_pull_request_count: int = Field(ge=0)
    rejected_pull_request_titles: tuple[str, ...] = ()


class PatchBundle(ContractModel):
    cursor: str
    report: RunReport
    remembered_findings: tuple[RememberedFinding, ...]


class TrialBundle(ContractModel):
    results: tuple[TrialResult, ...]
