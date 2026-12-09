from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from antibody.contracts.finding.enums import FindingOrigin


class Candidate(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    origin: FindingOrigin
    pull_request_number: int = Field(ge=1)
    author_login: str
    is_bot_author: bool
    author_association: str
    body: str
    diff_hunk: str | None = None
    path: str | None
    line: int | None
    url: str
    created_at: AwareDatetime
