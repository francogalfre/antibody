from pydantic import AwareDatetime, Field

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.enums import GroupOutcomeKind
from antibody.contracts.state.enums import AntibodyEffect
from antibody.contracts.trial.schema import TrialResult


class GroupOutcome(ContractModel):
    group_fingerprint: str | None
    kind: GroupOutcomeKind
    reasons: tuple[str, ...] = ()
    pull_request_url: str | None = None


class AntibodyMeasurement(ContractModel):
    path: str
    group_fingerprint: str
    effect: AntibodyEffect
    findings_before_count: int = Field(ge=0)
    findings_after_count: int = Field(ge=0)


class RunReport(ContractModel):
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    mode: RunMode
    started_at: AwareDatetime
    finished_at: AwareDatetime
    findings_count: int = Field(ge=0)
    audit: HarnessAudit | None = None
    groups: tuple[Group, ...]
    patches: tuple[Patch, ...]
    outcomes: tuple[GroupOutcome, ...] = ()
    trials: tuple[TrialResult, ...] = ()
    trial_notes: tuple[str, ...] = ()
    measurements: tuple[AntibodyMeasurement, ...] = ()
    skipped_group_fingerprints: tuple[str, ...]
    cost_in_dollars: float = Field(ge=0)
