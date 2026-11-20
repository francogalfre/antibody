from typing import Literal

from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.enums import FindingSource, Severity
from antibody.contracts.patch.enums import GuardrailRung
from antibody.contracts.state.enums import AntibodyEffect


class SeenGroup(ContractModel):
    fingerprint: str
    first_seen_at: AwareDatetime
    last_seen_at: AwareDatetime
    pull_request_url: str | None


class RememberedFinding(ContractModel):
    id: str
    source: FindingSource
    pull_request_number: int = Field(ge=1)
    url: str
    problem: str
    severity: Severity
    created_at: AwareDatetime


class TrackedRule(ContractModel):
    path: str
    group_fingerprint: str
    created_at: AwareDatetime
    findings_before_count: int = Field(ge=0)
    findings_after_count: int | None = Field(ge=0)
    rung: GuardrailRung | None = None
    pull_request_url: str | None = None
    branch_name: str | None = None
    merged_at: AwareDatetime | None = None
    finding_ids: tuple[str, ...] = ()
    effect: AntibodyEffect = AntibodyEffect.PENDING


class MergedPullRequest(ContractModel):
    branch_name: str
    merged_at: AwareDatetime


class StateFile(ContractModel):
    version: Literal[1] = 1
    cursor: str | None = None
    is_vaccinated: bool = False
    seen_groups: tuple[SeenGroup, ...] = ()
    remembered_findings: tuple[RememberedFinding, ...] = ()
    tracked_rules: tuple[TrackedRule, ...] = ()
