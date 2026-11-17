from datetime import UTC, datetime

from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.sources.candidate.schema import Candidate
from antibody.sources.dispatch.parse import parse_candidates

REPOSITORY = "acme/widgets"
BODY = "Please add a changelog entry for every user-facing change."


def build_candidate(
    candidate_id: str, author_login: str, author_association: str, *, is_bot_author: bool
) -> Candidate:
    return Candidate(
        id=candidate_id,
        origin=FindingOrigin.REVIEW_THREAD,
        pull_request_number=3,
        author_login=author_login,
        is_bot_author=is_bot_author,
        author_association=author_association,
        body=BODY,
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/3#discussion_r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def test_humans_without_a_relationship_are_dropped_but_bots_are_kept() -> None:
    candidates = (
        build_candidate("a", "stranger", "NONE", is_bot_author=False),
        build_candidate("b", "newcomer", "FIRST_TIME_CONTRIBUTOR", is_bot_author=False),
        build_candidate("c", "maintainer", "MEMBER", is_bot_author=False),
        build_candidate("d", "coderabbitai", "NONE", is_bot_author=True),
    )

    findings = parse_candidates(candidates, REPOSITORY, AntibodyConfiguration())

    assert [finding.author_login for finding in findings] == ["maintainer", "coderabbitai"]

    assert [finding.source for finding in findings] == [
        FindingSource.HUMAN,
        FindingSource.CODERABBIT,
    ]


def test_ignored_authors_are_dropped() -> None:
    candidates = (build_candidate("a", "maintainer", "MEMBER", is_bot_author=False),)
    configuration = AntibodyConfiguration(ignored_authors=("Maintainer",))

    assert parse_candidates(candidates, REPOSITORY, configuration) == ()


def test_disabled_sources_are_dropped() -> None:
    candidates = (build_candidate("a", "maintainer", "MEMBER", is_bot_author=False),)
    configuration = AntibodyConfiguration(sources=(FindingSource.CI,))

    assert parse_candidates(candidates, REPOSITORY, configuration) == ()


def test_finding_ids_are_stable_for_the_same_source() -> None:
    candidates = (build_candidate("a", "maintainer", "MEMBER", is_bot_author=False),)

    first = parse_candidates(candidates, REPOSITORY, AntibodyConfiguration())
    second = parse_candidates(candidates, REPOSITORY, AntibodyConfiguration())

    assert first[0].id == second[0].id
