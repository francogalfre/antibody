from datetime import datetime

from antibody.github.collect.documents import THREADS_SELECTION
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Connection,
    PullRequestThreads,
    ReviewThread,
)
from antibody.github.collect.window import collect_within_window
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


def narrow_threads(pull_request: PullRequestThreads, since: datetime) -> PullRequestThreads:
    """Keep only the threads that have a comment at or after `since`.

    Args:
        pull_request: A pull request with its review threads.
        since: The start of the collection window.

    Returns:
        A copy of the pull request with the recent threads only.
    """
    recent = tuple(
        thread for thread in pull_request.review_threads.nodes if is_thread_new(thread, since)
    )

    return pull_request.model_copy(
        update={"review_threads": Connection[ReviewThread](nodes=recent)}
    )


def has_threads(pull_request: PullRequestThreads) -> bool:
    """Tell whether a pull request still has review threads.

    Args:
        pull_request: A narrowed pull request.

    Returns:
        True when at least one thread remains.
    """
    return bool(pull_request.review_threads.nodes)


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
        collector_name="threads",
        repository=repository,
        since=since,
        query=THREADS_QUERY,
        node_model=PullRequestThreads,
    )

    return await collect_within_window(transport, request, narrow_threads, has_threads)
