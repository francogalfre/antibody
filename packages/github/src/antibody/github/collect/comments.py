from datetime import datetime

from antibody.github.collect.documents import ISSUE_COMMENTS_SELECTION
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Comment,
    Connection,
    PullRequestIssueComments,
)
from antibody.github.transport.schema import GraphQLTransport

ISSUE_COMMENTS_QUERY = build_query(ISSUE_COMMENTS_SELECTION)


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
        repository=repository,
        since=since,
        query=ISSUE_COMMENTS_QUERY,
        node_model=PullRequestIssueComments,
    )
    pull_requests = await collect_pull_requests(transport, request)
    kept = tuple(
        pull_request.model_copy(
            update={
                "comments": Connection[Comment](
                    nodes=tuple(
                        comment
                        for comment in pull_request.comments.nodes
                        if comment.created_at >= since
                    )
                )
            }
        )
        for pull_request in pull_requests
    )
    return tuple(pull_request for pull_request in kept if pull_request.comments.nodes)
