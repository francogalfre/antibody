from collections.abc import Sequence
from datetime import datetime

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    OpenedPullRequest,
    PullRequestRequest,
    TreeRequest,
)
from antibody.github.transport.schema import JsonObject


class FakeGraphQLTransport:
    def __init__(self, responses: Sequence[JsonObject | Exception]) -> None:
        self._responses = list(responses)
        self.queries_sent: list[str] = []
        self.variables_sent: list[JsonObject] = []

    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Return or raise the next scripted response and record the request."""
        self.queries_sent.append(query)
        self.variables_sent.append(variables)

        match self._responses.pop(0):
            case Exception() as failure:
                raise failure

            case response:
                return response


class FakeRestTransport:
    def __init__(self) -> None:
        self.operations: list[str] = []

    async def read_branch_head_sha(self, repository: str, branch_name: str) -> str:
        """Record the read and return a fixed commit sha."""
        self.operations.append(f"read_branch_head_sha:{repository}:{branch_name}")
        return "head-sha"

    async def read_commit_tree_sha(self, repository: str, commit_sha: str) -> str:
        """Record the read and return a fixed tree sha."""
        self.operations.append(f"read_commit_tree_sha:{repository}:{commit_sha}")
        return "base-tree-sha"

    async def create_branch_reference(self, reference: BranchReference) -> None:
        """Record the branch creation."""
        self.operations.append(f"create_branch_reference:{reference.branch_name}")

    async def move_branch_reference(self, reference: BranchReference) -> None:
        """Record the branch move."""
        self.operations.append(f"move_branch_reference:{reference.commit_sha}")

    async def create_tree(self, request: TreeRequest) -> str:
        """Record the tree creation and return a fixed sha."""
        self.operations.append(f"create_tree:{request.base_tree_sha}:{len(request.files)}")
        return "new-tree-sha"

    async def create_commit(self, creation: CommitCreation) -> str:
        """Record the commit creation and return a fixed sha."""
        self.operations.append(f"create_commit:{creation.tree_sha}:{creation.parent_sha}")
        return "new-commit-sha"

    async def create_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest:
        """Record the pull request and return a fixed result."""
        self.operations.append(f"create_pull_request:{request.head_branch}")
        return OpenedPullRequest(number=1, url=f"https://github.com/{request.repository}/pull/1")


class FakeSleeper:
    def __init__(self) -> None:
        self.durations_in_seconds: list[float] = []

    async def sleep(self, duration_in_seconds: float) -> None:
        """Record the duration without waiting."""
        self.durations_in_seconds.append(duration_in_seconds)


class FakeClock:
    def __init__(self, current_time: datetime) -> None:
        self._current_time = current_time

    def now(self) -> datetime:
        """Return the fixed time."""
        return self._current_time
