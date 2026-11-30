from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.schema import TrialResult


class Reading(BaseModel):
    model_config = ConfigDict(frozen=True)

    findings: tuple[Finding, ...]
    lookback_in_days: int = Field(ge=1)
    window_start: AwareDatetime
    window_end: AwareDatetime
    scanned_pull_request_count: int = Field(ge=0)
    ignored_author_count: int = Field(default=0, ge=0)
    environment_noise_count: int = Field(default=0, ge=0)
    recurring_group_count: int = Field(default=0, ge=0)
    minimum_pull_requests_per_group: int = Field(ge=2)


class ReasoningParts(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_sentence: str
    alternatives: tuple[str, ...]
    notes: tuple[str, ...]


class BodyInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    repository: str
    patch: Patch
    group: Group | None
    cost_in_dollars: float
    trial: TrialResult | None
    audit: HarnessAudit | None = None
    reading: Reading | None = None
    feedback_url: str = ""
