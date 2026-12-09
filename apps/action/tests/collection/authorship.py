from antibody.action.collection.authorship import convert_authorship, read_authorship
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

    reading = await read_authorship(client, "acme/widgets", NOW, findings)

    assert [item.is_agent_authored for item in reading.findings] == [True, False, True, False]


async def test_no_request_is_made_without_findings() -> None:
    client = FakeGitHubClient()

    reading = await read_authorship(client, "acme/widgets", NOW, ())

    assert reading.findings == ()
    assert client.read_calls == []


async def test_findings_of_bot_pull_requests_are_dropped_and_changed_paths_are_kept() -> None:
    client = FakeGitHubClient(
        authorships=(
            PullRequestAuthorship(
                pull_request_number=1,
                author_login="dependabot",
                commit_messages=(),
                is_author_bot=True,
                changed_paths=("package.json",),
            ),
            PullRequestAuthorship(
                pull_request_number=2,
                author_login="maintainer",
                commit_messages=(),
                changed_paths=("apps/web/src/form.tsx",),
            ),
        )
    )
    findings = tuple(build_finding(f"f{number}", number) for number in (1, 2))

    reading = await read_authorship(client, "acme/widgets", NOW, findings)

    assert [item.pull_request_number for item in reading.findings] == [2]
    assert reading.changed_paths_by_pull_request == {2: ("apps/web/src/form.tsx",)}
