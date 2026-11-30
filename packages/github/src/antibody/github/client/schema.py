from datetime import datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict, SecretStr

from antibody.github.collect.schema import (
    PullRequestAuthorship,
    PullRequestFailedChecks,
    PullRequestIssueComments,
    PullRequestReviews,
    PullRequestThreads,
)
from antibody.github.labels.schema import LabelRequest
from antibody.github.publish.schema import (
    BranchRequest,
    CommitRequest,
    OpenedPullRequest,
    PullRequestRequest,
)
from antibody.github.pullrequests.schema import PullRequestSummary
from antibody.github.state.schema import StateWrite


class GitHubSettings(BaseModel):
    model_config = ConfigDict(frozen=True)

    github_token: SecretStr


class GitHubAppSettings(BaseModel):
    model_config = ConfigDict(frozen=True)

    github_app_id: str
    github_app_private_key: SecretStr


class GitHubClient(Protocol):
    async def collect_review_threads(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestThreads, ...]:
        """Collect review threads with comments since a moment."""
        ...

    async def collect_reviews(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestReviews, ...]:
        """Collect submitted reviews since a moment."""
        ...

    async def collect_issue_comments(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestIssueComments, ...]:
        """Collect pull request comments since a moment."""
        ...

    async def collect_failed_annotations(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestFailedChecks, ...]:
        """Collect failed check runs with annotations since a moment."""
        ...

    async def collect_pull_request_authorship(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestAuthorship, ...]:
        """Collect the author and commit messages of pull requests since a moment."""
        ...

    async def count_pull_requests(self, repository: str, since: datetime) -> int:
        """Count the pull requests updated since a moment."""
        ...

    async def ensure_points_budget(self, pull_request_count: int) -> None:
        """Refuse when the GraphQL points budget cannot cover a scan of that size."""
        ...

    async def create_branch(self, request: BranchRequest) -> str | None:
        """Create a branch from the base branch head."""
        ...

    async def commit_files(self, request: CommitRequest) -> str | None:
        """Commit file changes to a branch."""
        ...

    async def open_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest | None:
        """Open a pull request."""
        ...

    async def list_open_antibody_pull_requests(
        self, repository: str
    ) -> tuple[PullRequestSummary, ...]:
        """List the open pull requests Antibody opened."""
        ...

    async def list_rejected_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """List Antibody pull requests closed without a merge since a moment."""
        ...

    async def list_merged_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """List Antibody pull requests merged since a moment."""
        ...

    async def add_label(self, request: LabelRequest) -> bool:
        """Add a label to a pull request, creating it when missing."""
        ...

    async def read_default_branch(self, repository: str) -> str:
        """Read the default branch name of the repository."""
        ...

    async def list_default_branch_paths(self, repository: str) -> tuple[str, ...]:
        """List every file path on the default branch."""
        ...

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Read a text file from the default branch."""
        ...

    async def read_state_text(self, repository: str) -> str | None:
        """Read the state file from the state branch, or None when it does not exist."""
        ...

    async def write_state_text(self, request: StateWrite) -> str | None:
        """Commit the state file to the state branch, creating the orphan branch when missing."""
        ...
