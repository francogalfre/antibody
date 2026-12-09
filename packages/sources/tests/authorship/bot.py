from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.authorship.bot import (
    drop_bot_authored_findings,
    is_pull_request_bot_authored,
)
from antibody.sources.authorship.schema import PullRequestAuthorship


def build_finding(pull_request_number: int) -> Finding:
    return Finding(
        id=f"f{pull_request_number}",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=pull_request_number,
        author_login="maintainer-one",
        body="Body.",
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def build_authorship(
    pull_request_number: int, author_login: str, *, is_author_bot: bool = False
) -> PullRequestAuthorship:
    return PullRequestAuthorship(
        pull_request_number=pull_request_number,
        author_login=author_login,
        is_author_bot=is_author_bot,
    )


def test_dependabot_and_renovate_pull_requests_are_bot_authored() -> None:
    assert is_pull_request_bot_authored(build_authorship(1, "dependabot[bot]"))
    assert is_pull_request_bot_authored(build_authorship(1, "renovate"))


def test_an_unknown_account_typed_as_a_bot_is_bot_authored() -> None:
    assert is_pull_request_bot_authored(build_authorship(1, "acme-sync", is_author_bot=True))


def test_a_person_is_not_a_bot() -> None:
    assert not is_pull_request_bot_authored(build_authorship(1, "maintainer-one"))


def test_a_coding_agent_pull_request_is_kept_even_though_github_calls_it_a_bot() -> None:
    authorship = build_authorship(1, "copilot-swe-agent", is_author_bot=True)

    assert not is_pull_request_bot_authored(authorship)


def test_only_the_findings_of_bot_pull_requests_are_dropped() -> None:
    findings = (build_finding(1), build_finding(2))
    authorships = (build_authorship(1, "dependabot[bot]"), build_authorship(2, "maintainer-one"))

    kept = drop_bot_authored_findings(findings, authorships)

    assert [finding.pull_request_number for finding in kept] == [2]
