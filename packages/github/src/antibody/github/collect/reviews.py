from datetime import datetime

from antibody.github.collect.documents import REVIEWS_SELECTION
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Connection,
    PullRequestReviews,
    Review,
)
from antibody.github.transport.schema import GraphQLTransport

REVIEWS_QUERY = build_query(REVIEWS_SELECTION)


def is_review_new(review: Review, since: datetime) -> bool:
    """Tell whether a review was submitted at or after `since`.

    Args:
        review: A submitted review.
        since: The start of the collection window.

    Returns:
        True when the review has a submission time inside the window.
    """
    return review.submitted_at is not None and review.submitted_at >= since


async def collect_reviews(
    transport: GraphQLTransport, repository: str, since: datetime
) -> tuple[PullRequestReviews, ...]:
    """Collect submitted reviews, grouped by pull request.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        One entry per pull request that has reviews inside the window.
    """
    request = CollectionRequest[PullRequestReviews](
        repository=repository,
        since=since,
        query=REVIEWS_QUERY,
        node_model=PullRequestReviews,
    )
    pull_requests = await collect_pull_requests(transport, request)
    kept = tuple(
        pull_request.model_copy(
            update={
                "reviews": Connection[Review](
                    nodes=tuple(
                        review
                        for review in pull_request.reviews.nodes
                        if is_review_new(review, since)
                    )
                )
            }
        )
        for pull_request in pull_requests
    )
    return tuple(pull_request for pull_request in kept if pull_request.reviews.nodes)
