from datetime import datetime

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

OPENED_NUMBER = 77
DEFAULT_BRANCH_NAME = "trunk"


class FakeGitHubClient:
    def __init__(
        self,
        comments: tuple[PullRequestIssueComments, ...] = (),
        open_pull_requests: tuple[PullRequestSummary, ...] = (),
        rejected_pull_requests: tuple[PullRequestSummary, ...] = (),
        merged_pull_requests: tuple[PullRequestSummary, ...] = (),
        authorships: tuple[PullRequestAuthorship, ...] = (),
    ) -> None:
        self.state_text: str | None = None
        self.state_writes: list[StateWrite] = []
        self.pull_request_count = 0
        self.budget_checks: list[int] = []
        self.authorships = authorships
        self.comments = comments
        self.rejected_pull_requests = rejected_pull_requests
        self.merged_pull_requests = merged_pull_requests
        self.open_pull_requests = open_pull_requests
        self.read_calls: list[str] = []
        self.write_calls: list[str] = []
        self.pull_request_requests: list[PullRequestRequest] = []
        self.commit_requests: list[CommitRequest] = []

    async def collect_review_threads(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestThreads, ...]:
        """Return no threads."""
        self.read_calls.append(f"threads {repository} {since.isoformat()}")

        return ()

    async def collect_reviews(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestReviews, ...]:
        """Return no reviews."""
        self.read_calls.append(f"reviews {repository} {since.isoformat()}")

        return ()

    async def collect_issue_comments(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestIssueComments, ...]:
        """Return the scripted comments."""
        self.read_calls.append(f"comments {repository} {since.isoformat()}")

        return self.comments

    async def collect_failed_annotations(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestFailedChecks, ...]:
        """Return no failed checks."""
        self.read_calls.append(f"checks {repository} {since.isoformat()}")

        return ()

    async def collect_pull_request_authorship(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestAuthorship, ...]:
        """Return the scripted authorships."""
        self.read_calls.append(f"authorship {repository} {since.isoformat()}")

        return self.authorships

    async def count_pull_requests(self, repository: str, since: datetime) -> int:
        """Return the scripted pull request count."""
        self.read_calls.append(f"count {repository} {since.isoformat()}")

        return self.pull_request_count

    async def ensure_points_budget(self, pull_request_count: int) -> None:
        """Record the check."""
        self.budget_checks.append(pull_request_count)

    async def create_branch(self, request: BranchRequest) -> str | None:
        """Record the write."""
        self.write_calls.append("create_branch")

        return request.branch_name

    async def commit_files(self, request: CommitRequest) -> str | None:
        """Record the write."""
        self.write_calls.append("commit_files")
        self.commit_requests.append(request)

        return "a" * 40

    async def open_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest | None:
        """Record the write."""
        self.write_calls.append("open_pull_request")
        self.pull_request_requests.append(request)

        return OpenedPullRequest(
            number=OPENED_NUMBER,
            url=f"https://github.com/{request.repository}/pull/{OPENED_NUMBER}",
        )

    async def list_open_antibody_pull_requests(
        self, repository: str
    ) -> tuple[PullRequestSummary, ...]:
        """Return the scripted open pull requests."""
        self.read_calls.append(f"open {repository}")

        return self.open_pull_requests

    async def list_rejected_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """Return the scripted rejected pull requests."""
        self.read_calls.append(f"rejected {repository} {since.isoformat()}")

        return self.rejected_pull_requests

    async def list_merged_antibody_pull_requests(
        self, repository: str, since: datetime
    ) -> tuple[PullRequestSummary, ...]:
        """Return the scripted merged pull requests."""
        self.read_calls.append(f"merged {repository} {since.isoformat()}")

        return self.merged_pull_requests

    async def add_label(self, request: LabelRequest) -> bool:
        """Record the write."""
        self.write_calls.append(f"add_label {request.label_name}")

        return True

    async def read_default_branch(self, repository: str) -> str:
        """Return a default branch that differs from any workflow reference."""
        self.read_calls.append(f"branch {repository}")

        return DEFAULT_BRANCH_NAME

    async def list_default_branch_paths(self, repository: str) -> tuple[str, ...]:
        """Return no paths."""
        self.read_calls.append(f"paths {repository}")

        return ()

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Return no file."""
        self.read_calls.append(f"file {repository} {path}")

        return None

    async def read_state_text(self, repository: str) -> str | None:
        """Return the scripted state text."""
        self.read_calls.append(f"state {repository}")

        return self.state_text

    async def write_state_text(self, request: StateWrite) -> str | None:
        """Record the write, unless it is a dry run."""
        if request.is_dry_run:
            return None

        self.write_calls.append("write_state")
        self.state_writes.append(request)
        self.state_text = request.text

        return "b" * 40
