from antibody.contracts.finding.enums import FindingOrigin
from antibody.github.collect.schema import Comment, PullRequestIssueComments
from antibody.sources.candidate.actor import is_actor_a_bot
from antibody.sources.candidate.schema import Candidate


def build_comment_candidate(pull_request_number: int, comment: Comment) -> Candidate | None:
    """Turn a general pull request comment into a candidate.

    Args:
        pull_request_number: The pull request the comment belongs to.
        comment: An issue comment on the pull request.

    Returns:
        The candidate, or None when the author was deleted.
    """
    if comment.author is None:
        return None

    return Candidate(
        id=comment.id,
        origin=FindingOrigin.ISSUE_COMMENT,
        pull_request_number=pull_request_number,
        author_login=comment.author.login,
        is_bot_author=is_actor_a_bot(comment.author),
        author_association=comment.author_association,
        body=comment.body,
        path=None,
        line=None,
        url=comment.url,
        created_at=comment.created_at,
    )


def build_comment_candidates(
    pull_requests: tuple[PullRequestIssueComments, ...],
) -> tuple[Candidate, ...]:
    """Turn collected pull request comments into candidates.

    Args:
        pull_requests: Pull requests with their comments.

    Returns:
        One candidate per comment with a known author.
    """
    candidates = (
        build_comment_candidate(pull_request.number, comment)
        for pull_request in pull_requests
        for comment in pull_request.comments.nodes
    )

    return tuple(candidate for candidate in candidates if candidate is not None)
