from typing import Protocol

from pydantic import JsonValue

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    OpenedPullRequest,
    PullRequestRequest,
    TreeRequest,
)

type JsonObject = dict[str, JsonValue]


class GraphQLTransport(Protocol):
    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Run one GraphQL query and return its `data` object."""
        ...


class RestTransport(Protocol):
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
