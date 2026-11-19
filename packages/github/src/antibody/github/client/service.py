from datetime import datetime

from antibody.github.collect.annotations import collect_failed_annotations
from antibody.github.collect.comments import collect_issue_comments
from antibody.github.collect.reviews import collect_reviews
from antibody.github.collect.schema import (
    PullRequestFailedChecks,
    PullRequestIssueComments,
    PullRequestReviews,
    PullRequestThreads,
)
from antibody.github.collect.threads import collect_review_threads
from antibody.github.publish.branch import create_branch
from antibody.github.publish.commit import commit_files
from antibody.github.publish.request import open_pull_request
from antibody.github.publish.schema import (
    BranchRequest,
    CommitRequest,
    OpenedPullRequest,
    PullRequestRequest,
)
from antibody.github.transport.schema import GraphQLTransport, RestTransport


class TransportGitHubClient:
    def __init__(self, graphql: GraphQLTransport, rest: RestTransport) -> None:
        self._graphql = graphql
        self._rest = rest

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

    async def create_branch(self, request: BranchRequest) -> str | None:
        """Create a branch from the base branch head."""
        return await create_branch(self._rest, request)

    async def commit_files(self, request: CommitRequest) -> str | None:
        """Commit file changes to a branch."""
        return await commit_files(self._rest, request)

    async def open_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest | None:
        """Open a pull request."""
        return await open_pull_request(self._rest, request)
