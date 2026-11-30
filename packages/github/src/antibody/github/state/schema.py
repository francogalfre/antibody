from pydantic import BaseModel, ConfigDict


class StateWrite(BaseModel):
    model_config = ConfigDict(frozen=True)

    repository: str
    text: str
    is_dry_run: bool = True
