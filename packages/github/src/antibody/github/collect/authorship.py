from datetime import datetime

from antibody.github.collect.documents import AUTHORSHIP_SELECTION
from antibody.github.collect.limits import (
    BOT_ACTOR_TYPE_NAME,
    MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS,
)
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
    """Reduce a pull request to its author, truncated commit messages and changed files.

    Args:
        pull_request: A pull request with its author and commits.

    Returns:
        The pull request number, the author login (None for a deleted user), whether
        GitHub calls the author a bot, the messages and the changed file paths.
    """
    messages = tuple(
        node.commit.message[:MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS]
        for node in pull_request.commits.nodes
    )

    author = pull_request.author
    author_login = author.login if author else None
    is_author_bot = author is not None and author.type_name == BOT_ACTOR_TYPE_NAME

    return PullRequestAuthorship(
        pull_request_number=pull_request.number,
        author_login=author_login,
        commit_messages=messages,
        is_author_bot=is_author_bot,
        changed_paths=tuple(node.path for node in pull_request.files.nodes),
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
