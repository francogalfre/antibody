from datetime import datetime

from antibody.github.collect.documents import ISSUE_COMMENTS_SELECTION
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Comment,
    Connection,
    PullRequestIssueComments,
)
from antibody.github.collect.window import collect_within_window
from antibody.github.transport.schema import GraphQLTransport

ISSUE_COMMENTS_QUERY = build_query(ISSUE_COMMENTS_SELECTION)


def narrow_comments(
    pull_request: PullRequestIssueComments, since: datetime
) -> PullRequestIssueComments:
    """Keep only the comments written at or after `since`.

    Args:
        pull_request: A pull request with its comments.
        since: The start of the collection window.

    Returns:
        A copy of the pull request with the recent comments only.
    """
    recent = tuple(
        comment for comment in pull_request.comments.nodes if comment.created_at >= since
    )

    return pull_request.model_copy(update={"comments": Connection[Comment](nodes=recent)})


def has_comments(pull_request: PullRequestIssueComments) -> bool:
    """Tell whether a pull request still has comments.

    Args:
        pull_request: A narrowed pull request.

    Returns:
        True when at least one comment remains.
    """
    return bool(pull_request.comments.nodes)


async def collect_issue_comments(
    transport: GraphQLTransport, repository: str, since: datetime
) -> tuple[PullRequestIssueComments, ...]:
    """Collect general pull request comments, grouped by pull request.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        One entry per pull request that has comments inside the window.
    """
    request = CollectionRequest[PullRequestIssueComments](
        collector_name="issue_comments",
        repository=repository,
        since=since,
        query=ISSUE_COMMENTS_QUERY,
        node_model=PullRequestIssueComments,
    )

    return await collect_within_window(transport, request, narrow_comments, has_comments)
