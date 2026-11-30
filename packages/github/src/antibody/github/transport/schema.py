from dataclasses import dataclass
from typing import Protocol

from pydantic import JsonValue

from antibody.github.labels.schema import LabelAttachment, LabelCreation
from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    OpenedPullRequest,
    PullRequestRequest,
    TreeRequest,
)
from antibody.github.pullrequests.schema import PullRequestPageRequest, PullRequestSummary

type JsonObject = dict[str, JsonValue]


class GraphQLTransport(Protocol):
    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Run one GraphQL query and return its `data` object."""
        ...


class RestTransport(Protocol):
    async def find_branch_head_sha(self, repository: str, branch_name: str) -> str | None:
        """Return the commit sha a branch points at, or None when the branch does not exist."""
        ...

    async def read_branch_head_sha(self, repository: str, branch_name: str) -> str:
        """Return the commit sha a branch points at."""
        ...

    async def read_commit_tree_sha(self, repository: str, commit_sha: str) -> str:
        """Return the tree sha of a commit."""
        ...

    async def create_branch_reference(self, reference: BranchReference) -> None:
        """Create a branch pointing at a commit."""
        ...

    async def move_branch_reference(self, reference: BranchReference) -> None:
        """Point an existing branch at a commit."""
        ...

    async def create_tree(self, request: TreeRequest) -> str:
        """Create a tree from file changes and return its sha."""
        ...

    async def create_commit(self, creation: CommitCreation) -> str:
        """Create a commit and return its sha."""
        ...

    async def create_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest:
        """Open a pull request."""
        ...


class AppTransport(Protocol):
    async def read_installation_id(self, repository: str) -> int:
        """Return the id of the app installation that covers a repository."""
        ...

    async def create_installation_token(self, installation_id: int, repository: str) -> str:
        """Create an installation token limited to one repository."""
        ...


class PullRequestTransport(Protocol):
    async def read_pull_request_page(
        self, request: PullRequestPageRequest
    ) -> tuple[PullRequestSummary, ...]:
        """Read one page of pull requests, most recently updated first."""
        ...

    async def has_label(self, repository: str, label_name: str) -> bool:
        """Tell whether the repository already has a label."""
        ...

    async def create_label(self, request: LabelCreation) -> None:
        """Create a label in the repository."""
        ...

    async def attach_label(self, request: LabelAttachment) -> None:
        """Add an existing label to a pull request."""
        ...


class FileTransport(Protocol):
    async def read_default_branch_name(self, repository: str) -> str:
        """Return the default branch name of a repository."""
        ...

    async def read_tree_paths(self, repository: str, branch_name: str) -> tuple[str, ...]:
        """Return every file path in the tree of a branch."""
        ...

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Return the text of a file on the default branch, or None when it is not a file."""
        ...

    async def read_branch_file_text(
        self, repository: str, branch_name: str, path: str
    ) -> str | None:
        """Return the text of a file on a branch, or None when the file or the branch is missing."""
        ...


@dataclass(frozen=True)
class TransportBundle:
    graphql: GraphQLTransport
    rest: RestTransport
    pull_requests: PullRequestTransport
    files: FileTransport
