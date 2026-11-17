from antibody.contracts.finding.enums import FindingOrigin
from antibody.github.collect.schema import PullRequestReviews, Review
from antibody.sources.candidate.actor import is_actor_a_bot
from antibody.sources.candidate.schema import Candidate


def build_review_candidate(pull_request_number: int, review: Review) -> Candidate | None:
    """Turn a submitted review into a candidate.

    Args:
        pull_request_number: The pull request the review belongs to.
        review: A submitted review.

    Returns:
        The candidate, or None when the review was never submitted or its author was deleted.
    """
    if review.author is None or review.submitted_at is None:
        return None

    return Candidate(
        id=review.id,
        origin=FindingOrigin.REVIEW,
        pull_request_number=pull_request_number,
        author_login=review.author.login,
        is_bot_author=is_actor_a_bot(review.author),
        author_association=review.author_association,
        body=review.body,
        path=None,
        line=None,
        url=review.url,
        created_at=review.submitted_at,
    )


def build_review_candidates(pull_requests: tuple[PullRequestReviews, ...]) -> tuple[Candidate, ...]:
    """Turn collected reviews into candidates.

    Args:
        pull_requests: Pull requests with their reviews.

    Returns:
        One candidate per submitted review.
    """
    candidates = (
        build_review_candidate(pull_request.number, review)
        for pull_request in pull_requests
        for review in pull_request.reviews.nodes
    )

    return tuple(candidate for candidate in candidates if candidate is not None)
