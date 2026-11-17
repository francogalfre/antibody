from datetime import datetime

from antibody.github.collect.documents import THREADS_SELECTION
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Connection,
    PullRequestThreads,
    ReviewThread,
)
from antibody.github.transport.schema import GraphQLTransport

THREADS_QUERY = build_query(THREADS_SELECTION)


def is_thread_new(thread: ReviewThread, since: datetime) -> bool:
    """Tell whether any comment of the thread was written at or after `since`.

    Args:
        thread: A review thread.
        since: The start of the collection window.

    Returns:
        True when the thread has a comment inside the window.
    """
    return any(comment.created_at >= since for comment in thread.comments.nodes)


async def collect_review_threads(
    transport: GraphQLTransport, repository: str, since: datetime
) -> tuple[PullRequestThreads, ...]:
    """Collect review threads with their comments, grouped by pull request.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        One entry per pull request that has threads inside the window.
    """
    request = CollectionRequest[PullRequestThreads](
        repository=repository,
        since=since,
        query=THREADS_QUERY,
        node_model=PullRequestThreads,
    )
    pull_requests = await collect_pull_requests(transport, request)
    kept = tuple(
        pull_request.model_copy(
            update={
                "review_threads": Connection[ReviewThread](
                    nodes=tuple(
                        thread
                        for thread in pull_request.review_threads.nodes
                        if is_thread_new(thread, since)
                    )
                )
            }
        )
        for pull_request in pull_requests
    )
    return tuple(pull_request for pull_request in kept if pull_request.review_threads.nodes)
