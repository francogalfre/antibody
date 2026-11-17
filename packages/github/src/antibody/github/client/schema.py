from datetime import datetime
from typing import Protocol

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from antibody.github.collect.schema import (
    PullRequestFailedChecks,
    PullRequestIssueComments,
    PullRequestReviews,
    PullRequestThreads,
)
from antibody.github.publish.schema import (
    BranchRequest,
    CommitRequest,
    OpenedPullRequest,
    PullRequestRequest,
)


class GitHubSettings(BaseSettings):
    model_config = SettingsConfigDict(frozen=True, extra="ignore")

    github_token: SecretStr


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

    async def create_branch(self, request: BranchRequest) -> str | None:
        """Create a branch from the base branch head."""
        ...

    async def commit_files(self, request: CommitRequest) -> str | None:
        """Commit file changes to a branch."""
        ...

    async def open_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest | None:
        """Open a pull request."""
        ...
