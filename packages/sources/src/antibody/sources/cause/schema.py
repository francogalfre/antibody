from pydantic import BaseModel, ConfigDict

from antibody.contracts.group.enums import FailureCause


class FailureCauseHint(BaseModel):
    model_config = ConfigDict(frozen=True)

    group_id: str
    cause: FailureCause
    reason: str
