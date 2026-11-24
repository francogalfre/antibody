from datetime import datetime

from antibody.github.collect.annotations import collect_failed_annotations
from antibody.github.collect.authorship import collect_pull_request_authorship
from antibody.github.collect.comments import collect_issue_comments
from antibody.github.collect.count import count_pull_requests
from antibody.github.collect.reviews import collect_reviews
from antibody.github.collect.schema import (
    PullRequestAuthorship,
    PullRequestFailedChecks,
    PullRequestIssueComments,
    PullRequestReviews,
    PullRequestThreads,
)
from antibody.github.collect.threads import collect_review_threads
from antibody.github.files.branch import read_repository_default_branch
from antibody.github.files.read import read_repository_file
from antibody.github.files.tree import list_default_branch_paths
from antibody.github.labels.add import add_label
from antibody.github.labels.schema import LabelRequest
from antibody.github.preflight.check import ensure_points_budget
from antibody.github.publish.branch import create_branch
from antibody.github.publish.commit import commit_files
from antibody.github.publish.request import open_pull_request
from antibody.github.publish.schema import (
    BranchRequest,
    CommitRequest,
    OpenedPullRequest,
    PullRequestRequest,
)
from antibody.github.pullrequests.list import (
    list_merged_antibody_pull_requests,
    list_open_antibody_pull_requests,
    list_rejected_antibody_pull_requests,
)
from antibody.github.pullrequests.schema import PullRequestSummary
from antibody.github.state.read import read_state_text
from antibody.github.state.schema import StateWrite
from antibody.github.state.write import write_state_text
from antibody.github.transport.schema import TransportBundle


class TransportGitHubClient:
    def __init__(self, transports: TransportBundle) -> None:
        self._graphql = transports.graphql
        self._rest = transports.rest
        self._pull_requests = transports.pull_requests
        self._files = transports.files

    async def collect_review_threads(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestThreads, ...]:
        """Collect review threads since a moment."""
        return await collect_review_threads(self._graphql, repository, since)

    async def collect_reviews(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestReviews, ...]:
        """Collect submitted reviews since a moment."""
        return await collect_reviews(self._graphql, repository, since)

    async def collect_issue_comments(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestIssueComments, ...]:
        """Collect pull request comments since a moment."""
        return await collect_issue_comments(self._graphql, repository, since)

    async def collect_failed_annotations(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestFailedChecks, ...]:
        """Collect failed check runs and annotations since a moment."""
        return await collect_failed_annotations(self._graphql, repository, since)

    async def collect_pull_request_authorship(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestAuthorship, ...]:
        """Collect the author and commit messages of pull requests since a moment."""
        return await collect_pull_request_authorship(self._graphql, repository, since)

    async def count_pull_requests(self, repository: str, since: datetime) -> int:
        """Count the pull requests updated since a moment."""
        return await count_pull_requests(self._graphql, repository, since)

    async def ensure_points_budget(self, pull_request_count: int) -> None:
        """Refuse when the GraphQL points budget cannot cover a scan of that size."""
        await ensure_points_budget(self._graphql, pull_request_count)

    async def create_branch(self, request: BranchRequest) -> str | None:
        """Create a branch from the base branch head."""
        return await create_branch(self._rest, request)

    async def commit_files(self, request: CommitRequest) -> str | None:
        """Commit file changes to a branch."""
        return await commit_files(self._rest, request)

    async def open_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest | None:
        """Open a pull request."""
        return await open_pull_request(self._rest, request)

    async def list_open_antibody_pull_requests(
        self, repository: str
    ) -> tuple[PullRequestSummary, ...]:
        """List the open pull requests Antibody opened."""
        return await list_open_antibody_pull_requests(self._pull_requests, repository)

    async def list_rejected_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """List Antibody pull requests closed without a merge since a moment."""
        return await list_rejected_antibody_pull_requests(self._pull_requests, repository, since)

    async def list_merged_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """List Antibody pull requests merged since a moment."""
        return await list_merged_antibody_pull_requests(self._pull_requests, repository, since)

    async def add_label(self, request: LabelRequest) -> bool:
        """Add a label to a pull request, creating it when missing."""
        return await add_label(self._pull_requests, request)

    async def read_default_branch(self, repository: str) -> str:
        """Read the default branch name of the repository."""
        return await read_repository_default_branch(self._files, repository)

    async def list_default_branch_paths(self, repository: str) -> tuple[str, ...]:
        """List every file path on the default branch."""
        return await list_default_branch_paths(self._files, repository)

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Read a text file from the default branch."""
        return await read_repository_file(self._files, repository, path)

    async def read_state_text(self, repository: str) -> str | None:
        """Read the state file from the state branch, or None when it does not exist."""
        return await read_state_text(self._files, repository)

    async def write_state_text(self, request: StateWrite) -> str | None:
        """Commit the state file to the state branch, creating the orphan branch when missing."""
        return await write_state_text(self._rest, request)
