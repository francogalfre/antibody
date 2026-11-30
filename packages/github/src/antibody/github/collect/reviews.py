from datetime import datetime

from antibody.github.collect.documents import REVIEWS_SELECTION
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import (
    CollectionRequest,
    Connection,
    PullRequestReviews,
    Review,
)
from antibody.github.collect.window import collect_within_window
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


def narrow_reviews(pull_request: PullRequestReviews, since: datetime) -> PullRequestReviews:
    """Keep only the reviews submitted at or after `since`.

    Args:
        pull_request: A pull request with its reviews.
        since: The start of the collection window.

    Returns:
        A copy of the pull request with the recent reviews only.
    """
    recent = tuple(review for review in pull_request.reviews.nodes if is_review_new(review, since))

    return pull_request.model_copy(update={"reviews": Connection[Review](nodes=recent)})


def has_reviews(pull_request: PullRequestReviews) -> bool:
    """Tell whether a pull request still has reviews.

    Args:
        pull_request: A narrowed pull request.

    Returns:
        True when at least one review remains.
    """
    return bool(pull_request.reviews.nodes)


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
        collector_name="reviews",
        repository=repository,
        since=since,
        query=REVIEWS_QUERY,
        node_model=PullRequestReviews,
    )

    return await collect_within_window(transport, request, narrow_reviews, has_reviews)
