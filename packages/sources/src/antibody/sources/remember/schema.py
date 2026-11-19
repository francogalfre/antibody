from datetime import datetime

from pydantic import BaseModel, ConfigDict

from antibody.contracts.finding.schema import Finding
from antibody.contracts.state.schema import RememberedFinding


class MergeRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    findings: tuple[Finding, ...]
    remembered_findings: tuple[RememberedFinding, ...]
    repository: str
    lookback_in_days: int
    now: datetime
