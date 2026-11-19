from pydantic import BaseModel, ConfigDict


class LabelModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class LabelRequest(LabelModel):
    repository: str
    pull_request_number: int
    label_name: str
    is_dry_run: bool = True


class LabelCreation(LabelModel):
    repository: str
    name: str
    color: str
    description: str


class LabelAttachment(LabelModel):
    repository: str
    pull_request_number: int
    label_name: str
