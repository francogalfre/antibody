from pydantic import AwareDatetime, BaseModel, ConfigDict

from antibody.github.pullrequests.enums import PullRequestState


class PullRequestModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class PullRequestSummary(PullRequestModel):
    number: int
    title: str
    url: str
    head_branch: str
    head_repository: str | None
    base_repository: str
    author_login: str | None
    label_names: tuple[str, ...]
    created_at: AwareDatetime
    updated_at: AwareDatetime
    closed_at: AwareDatetime | None
    merged_at: AwareDatetime | None


class PullRequestPageRequest(PullRequestModel):
    repository: str
    state: PullRequestState
    page_number: int
