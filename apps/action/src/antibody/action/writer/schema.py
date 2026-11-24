from pydantic import BaseModel, ConfigDict

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.schema import Patch
from antibody.contracts.trial.schema import TrialResult


class BodyInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    repository: str
    patch: Patch
    group: Group | None
    cost_in_dollars: float
    trial: TrialResult | None
    audit: HarnessAudit | None = None
