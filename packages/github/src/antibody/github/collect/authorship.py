from datetime import datetime

from antibody.github.collect.documents import AUTHORSHIP_SELECTION
from antibody.github.collect.limits import MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    PullRequestAuthorship,
    PullRequestCommitMessages,
)
from antibody.github.transport.schema import GraphQLTransport

AUTHORSHIP_QUERY = build_query(AUTHORSHIP_SELECTION)


def describe_authorship(pull_request: PullRequestCommitMessages) -> PullRequestAuthorship:
    """Reduce a pull request to its author and truncated commit messages.

    Args:
        pull_request: A pull request with its author and commits.

    Returns:
        The pull request number, the author login (None for a deleted user) and the messages.
    """
    messages = tuple(
        node.commit.message[:MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS]
        for node in pull_request.commits.nodes
    )

    author_login = pull_request.author.login if pull_request.author else None

    return PullRequestAuthorship(
        pull_request_number=pull_request.number,
        author_login=author_login,
        commit_messages=messages,
    )


async def collect_pull_request_authorship(
    transport: GraphQLTransport, repository: str, since: datetime
) -> tuple[PullRequestAuthorship, ...]:
    """Collect the author and commit messages of every pull request updated since a moment.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        One entry per pull request updated at or after `since`.
    """
    request = CollectionRequest[PullRequestCommitMessages](
        collector_name="authorship",
        repository=repository,
        since=since,
        query=AUTHORSHIP_QUERY,
        node_model=PullRequestCommitMessages,
    )

    pull_requests = await collect_pull_requests(transport, request)

    return tuple(describe_authorship(pull_request) for pull_request in pull_requests)
