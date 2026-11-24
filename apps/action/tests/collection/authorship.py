from antibody.action.collection.authorship import convert_authorship, mark_findings_by_authorship
from antibody.action.testing.builders import NOW, build_finding
from antibody.action.testing.client import FakeGitHubClient
from antibody.github.collect.schema import PullRequestAuthorship


def test_a_deleted_author_becomes_an_empty_login() -> None:
    authorship = PullRequestAuthorship(
        pull_request_number=3, author_login=None, commit_messages=("fix",)
    )

    converted = convert_authorship(authorship)

    assert converted.author_login == ""
    assert converted.commit_messages == ("fix",)


async def test_findings_of_agent_pull_requests_are_flagged_and_ghosts_are_not() -> None:
    client = FakeGitHubClient(
        authorships=(
            PullRequestAuthorship(
                pull_request_number=1, author_login="copilot-swe-agent", commit_messages=()
            ),
            PullRequestAuthorship(pull_request_number=2, author_login=None, commit_messages=()),
            PullRequestAuthorship(
                pull_request_number=3,
                author_login="maintainer",
                commit_messages=("Co-Authored-By: Claude <noreply@anthropic.com>",),
            ),
        )
    )
    findings = tuple(build_finding(f"f{number}", number) for number in (1, 2, 3, 4))

    marked = await mark_findings_by_authorship(client, "acme/widgets", NOW, findings)

    assert [item.is_agent_authored for item in marked] == [True, False, True, False]


async def test_no_request_is_made_without_findings() -> None:
    client = FakeGitHubClient()

    assert await mark_findings_by_authorship(client, "acme/widgets", NOW, ()) == ()
    assert client.read_calls == []
