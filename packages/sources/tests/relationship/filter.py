from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin
from antibody.sources.candidate.schema import Candidate
from antibody.sources.relationship.filter import is_author_ignored, is_author_unrelated


def build_candidate(author_login: str, author_association: str) -> Candidate:
    return Candidate(
        id="comment-1",
        origin=FindingOrigin.REVIEW_THREAD,
        pull_request_number=3,
        author_login=author_login,
        is_bot_author=False,
        author_association=author_association,
        body="Please add a changelog entry for every change.",
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/3#discussion_r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_authors_without_a_relationship_are_unrelated() -> None:
    for association in ("NONE", "FIRST_TIMER", "FIRST_TIME_CONTRIBUTOR"):
        assert is_author_unrelated(build_candidate("someone", association))


def test_authors_with_a_relationship_are_related() -> None:
    for association in ("OWNER", "MEMBER", "COLLABORATOR", "CONTRIBUTOR"):
        assert not is_author_unrelated(build_candidate("someone", association))


def test_ignored_authors_match_regardless_of_case_and_bot_suffix() -> None:
    candidate = build_candidate("Renovate", "MEMBER")

    assert is_author_ignored(candidate, ("renovate[bot]",))
    assert not is_author_ignored(candidate, ("dependabot",))
