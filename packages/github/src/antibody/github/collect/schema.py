from datetime import datetime

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from antibody.github.transport.schema import JsonObject


class GitHubModel(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True, alias_generator=to_camel)


class Actor(GitHubModel):
    login: str
    type_name: str = Field(alias="__typename")


class Connection[NodeT](GitHubModel):
    nodes: tuple[NodeT, ...]


class PageInfo(GitHubModel):
    has_next_page: bool
    end_cursor: str | None = None


class Comment(GitHubModel):
    id: str
    author: Actor | None
    author_association: str
    body: str
    diff_hunk: str | None = None
    created_at: AwareDatetime
    url: str


class ReviewThread(GitHubModel):
    id: str
    is_resolved: bool
    is_outdated: bool
    path: str
    line: int | None
    comments: Connection[Comment]


class Review(GitHubModel):
    id: str
    author: Actor | None
    author_association: str
    body: str
    state: str
    submitted_at: AwareDatetime | None
    url: str


class AnnotationPosition(GitHubModel):
    line: int


class AnnotationLocation(GitHubModel):
    start: AnnotationPosition


class CheckAnnotation(GitHubModel):
    path: str
    message: str
    title: str | None
    annotation_level: str | None
    raw_details: str | None = None
    location: AnnotationLocation | None


class CheckStep(GitHubModel):
    name: str
    number: int
    conclusion: str | None


class CheckRun(GitHubModel):
    id: str
    name: str
    conclusion: str | None
    details_url: str | None
    summary: str | None
    text: str | None
    completed_at: AwareDatetime | None
    annotations: Connection[CheckAnnotation]
    steps: Connection[CheckStep] = Connection[CheckStep](nodes=())
    workflow_name: str | None = None


class Workflow(GitHubModel):
    name: str


class WorkflowRun(GitHubModel):
    workflow: Workflow


class CheckSuite(GitHubModel):
    workflow_run: WorkflowRun | None = None
    check_runs: Connection[CheckRun]


class Commit(GitHubModel):
    check_suites: Connection[CheckSuite]


class CommitNode(GitHubModel):
    commit: Commit


class Author(GitHubModel):
    login: str
    type_name: str | None = Field(default=None, alias="__typename")


class PullRequestNode(GitHubModel):
    number: int
    url: str
    updated_at: AwareDatetime
    author: Author | None = None


class PullRequestThreads(PullRequestNode):
    review_threads: Connection[ReviewThread]


class PullRequestReviews(PullRequestNode):
    reviews: Connection[Review]


class PullRequestIssueComments(PullRequestNode):
    comments: Connection[Comment]


class PullRequestCommits(PullRequestNode):
    commits: Connection[CommitNode]


class CommitMessage(GitHubModel):
    message: str


class CommitMessageNode(GitHubModel):
    commit: CommitMessage


class ChangedFile(GitHubModel):
    path: str


class PullRequestCommitMessages(PullRequestNode):
    commits: Connection[CommitMessageNode]
    files: Connection[ChangedFile] = Connection[ChangedFile](nodes=())


class PullRequestAuthorship(GitHubModel):
    pull_request_number: int
    author_login: str | None
    commit_messages: tuple[str, ...]
    is_author_bot: bool = False
    changed_paths: tuple[str, ...] = ()


class PullRequestFailedChecks(PullRequestNode):
    check_runs: tuple[CheckRun, ...]


class PullRequestConnection(GitHubModel):
    page_info: PageInfo
    nodes: tuple[JsonObject, ...]


class RepositoryPullRequests(GitHubModel):
    pull_requests: PullRequestConnection


class PullRequestsPage(GitHubModel):
    repository: RepositoryPullRequests


class CollectionRequest[NodeT: PullRequestNode](BaseModel):
    model_config = ConfigDict(frozen=True)

    collector_name: str
    repository: str
    since: datetime
    query: str
    node_model: type[NodeT]
