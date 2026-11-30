from collections.abc import Mapping, Sequence
from datetime import datetime

from antibody.github.labels.schema import LabelAttachment, LabelCreation
from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    FileChange,
    OpenedPullRequest,
    PullRequestRequest,
    TreeRequest,
)
from antibody.github.pullrequests.enums import PullRequestState
from antibody.github.pullrequests.schema import PullRequestPageRequest, PullRequestSummary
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
    def __init__(self, missing_branch_names: Sequence[str] = ()) -> None:
        self._missing_branch_names = tuple(missing_branch_names)
        self.operations: list[str] = []
        self.committed_files: list[tuple[FileChange, ...]] = []

    async def find_branch_head_sha(self, repository: str, branch_name: str) -> str | None:
        """Record the read and return a fixed sha, or None for a scripted missing branch."""
        self.operations.append(f"find_branch_head_sha:{repository}:{branch_name}")

        if branch_name in self._missing_branch_names:
            return None

        return "head-sha"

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
        self.committed_files.append(request.files)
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


class FakeAppTransport:
    def __init__(self) -> None:
        self.operations: list[str] = []

    async def read_installation_id(self, repository: str) -> int:
        """Record the read and return a fixed installation id."""
        self.operations.append(f"read_installation_id:{repository}")
        return 42

    async def create_installation_token(self, installation_id: int, repository: str) -> str:
        """Record the creation and return a fixed token."""
        self.operations.append(f"create_installation_token:{installation_id}:{repository}")
        return "installation-token"


class FakePullRequestTransport:
    def __init__(
        self,
        pages_by_state: Mapping[PullRequestState, Sequence[tuple[PullRequestSummary, ...]]],
        existing_label_names: Sequence[str] = (),
    ) -> None:
        self._pages_by_state = pages_by_state
        self._label_names = set(existing_label_names)
        self.operations: list[str] = []

    async def read_pull_request_page(
        self, request: PullRequestPageRequest
    ) -> tuple[PullRequestSummary, ...]:
        """Return the scripted page, or an empty one past the end."""
        self.operations.append(f"read_pull_request_page:{request.state}:{request.page_number}")
        pages = self._pages_by_state.get(request.state, ())

        if request.page_number > len(pages):
            return ()

        return pages[request.page_number - 1]

    async def has_label(self, repository: str, label_name: str) -> bool:
        """Tell whether the label was scripted or created."""
        self.operations.append(f"has_label:{repository}:{label_name}")
        return label_name in self._label_names

    async def create_label(self, request: LabelCreation) -> None:
        """Record the creation and remember the label."""
        self.operations.append(f"create_label:{request.name}:{request.color}")
        self._label_names.add(request.name)

    async def attach_label(self, request: LabelAttachment) -> None:
        """Record the attachment."""
        self.operations.append(f"attach_label:{request.pull_request_number}:{request.label_name}")


class FakeFileTransport:
    def __init__(self, paths: Sequence[str], texts_by_path: Mapping[str, str]) -> None:
        self._paths = tuple(paths)
        self._texts_by_path = texts_by_path
        self.operations: list[str] = []

    async def read_default_branch_name(self, repository: str) -> str:
        """Record the read and return a fixed default branch."""
        self.operations.append(f"read_default_branch_name:{repository}")
        return "trunk"

    async def read_tree_paths(self, repository: str, branch_name: str) -> tuple[str, ...]:
        """Record the branch read and return the scripted paths."""
        self.operations.append(f"read_tree_paths:{repository}:{branch_name}")
        return self._paths

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Record the read and return the scripted text, or None for an unknown path."""
        self.operations.append(f"read_file_text:{repository}:{path}")
        return self._texts_by_path.get(path)

    async def read_branch_file_text(
        self, repository: str, branch_name: str, path: str
    ) -> str | None:
        """Record the read and return the text scripted under `branch:path`, or None."""
        self.operations.append(f"read_branch_file_text:{repository}:{branch_name}:{path}")
        return self._texts_by_path.get(f"{branch_name}:{path}")
