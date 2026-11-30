from pydantic import BaseModel, ConfigDict, Field


class PublishModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class BranchRequest(PublishModel):
    repository: str
    branch_name: str
    base_branch: str
    is_dry_run: bool = True


class FileChange(PublishModel):
    path: str
    content: str | None


class CommitRequest(PublishModel):
    repository: str
    branch_name: str
    base_branch: str
    message: str
    files: tuple[FileChange, ...] = Field(min_length=1)
    is_dry_run: bool = True


class PullRequestRequest(PublishModel):
    repository: str
    title: str
    body: str
    head_branch: str
    base_branch: str
    is_dry_run: bool = True


class OpenedPullRequest(PublishModel):
    number: int
    url: str


class BranchReference(PublishModel):
    repository: str
    branch_name: str
    commit_sha: str


class TreeRequest(PublishModel):
    repository: str
    base_tree_sha: str | None
    files: tuple[FileChange, ...]


class CommitCreation(PublishModel):
    repository: str
    message: str
    tree_sha: str
    parent_sha: str | None
