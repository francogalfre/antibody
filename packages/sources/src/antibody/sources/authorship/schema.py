from pydantic import BaseModel, ConfigDict, Field


class PullRequestAuthorship(BaseModel):
    model_config = ConfigDict(frozen=True)

    pull_request_number: int = Field(ge=1)
    author_login: str
    commit_messages: tuple[str, ...] = ()
    is_author_bot: bool = False
    changed_paths: tuple[str, ...] = ()
