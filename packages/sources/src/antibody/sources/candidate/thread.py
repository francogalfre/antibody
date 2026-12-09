from antibody.contracts.finding.enums import FindingOrigin
from antibody.github.collect.schema import PullRequestThreads, ReviewThread
from antibody.sources.candidate.actor import is_actor_a_bot
from antibody.sources.candidate.schema import Candidate


def build_thread_candidate(pull_request_number: int, thread: ReviewThread) -> Candidate | None:
    """Turn the first comment of a review thread into a candidate.

    Args:
        pull_request_number: The pull request the thread belongs to.
        thread: A review thread.

    Returns:
        The candidate, or None when the thread is empty or its author was deleted.
    """
    if not thread.comments.nodes:
        return None

    root = thread.comments.nodes[0]

    if root.author is None:
        return None

    return Candidate(
        id=root.id,
        origin=FindingOrigin.REVIEW_THREAD,
        pull_request_number=pull_request_number,
        author_login=root.author.login,
        is_bot_author=is_actor_a_bot(root.author),
        author_association=root.author_association,
        body=root.body,
        diff_hunk=root.diff_hunk,
        path=thread.path,
        line=thread.line,
        url=root.url,
        created_at=root.created_at,
    )


def build_thread_candidates(pull_requests: tuple[PullRequestThreads, ...]) -> tuple[Candidate, ...]:
    """Turn collected review threads into candidates.

    Args:
        pull_requests: Pull requests with their review threads.

    Returns:
        One candidate per non-empty thread.
    """
    candidates = (
        build_thread_candidate(pull_request.number, thread)
        for pull_request in pull_requests
        for thread in pull_request.review_threads.nodes
    )

    return tuple(candidate for candidate in candidates if candidate is not None)
