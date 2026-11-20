from antibody.action.scan.render import render_scan_report
from antibody.action.scan.run import scan_repository
from antibody.action.testing.builders import NOW, build_group
from antibody.action.testing.client import FakeGitHubClient
from antibody.action.testing.embedder import ConstantEmbedder
from antibody.github.collect.schema import Actor, Comment, Connection, PullRequestIssueComments


def build_pull_request(number: int, bodies: tuple[str, ...]) -> PullRequestIssueComments:
    comments = tuple(
        Comment(
            id=f"c{number}-{index}",
            author=Actor.model_validate({"login": "maintainer", "__typename": "User"}),
            author_association="MEMBER",
            body=body,
            created_at=NOW,
            url=f"https://github.com/acme/widgets/pull/{number}#c{index}",
        )
        for index, body in enumerate(bodies)
    )

    return PullRequestIssueComments(
        number=number,
        url=f"https://github.com/acme/widgets/pull/{number}",
        updated_at=NOW,
        comments=Connection[Comment](nodes=comments),
    )


async def test_scan_ranks_the_most_recurring_group_and_calls_no_model() -> None:
    client = FakeGitHubClient(
        comments=(
            build_pull_request(1, ("Please stop using any in the api package.",)),
            build_pull_request(2, ("Again: avoid any in the api package, please.",)),
            build_pull_request(3, ("You used any in the api package once more.",)),
            build_pull_request(4, ("ok",)),
        )
    )

    groups = await scan_repository(client, "acme/widgets", NOW, ConstantEmbedder())

    assert len(groups) == 1
    assert groups[0].pull_request_count == 3
    assert client.write_calls == []


async def test_scan_with_no_recurrence_reports_nothing() -> None:
    client = FakeGitHubClient(comments=(build_pull_request(1, ("Please fix this soon.",)),))

    groups = await scan_repository(client, "acme/widgets", NOW, ConstantEmbedder())

    assert groups == ()
    assert (
        render_scan_report("acme/widgets", groups) == "No recurring problems found in acme/widgets."
    )


def test_report_lists_ranked_groups_with_counts() -> None:
    report = render_scan_report("acme/widgets", (build_group((1, 2, 3)),))

    assert "1. Avoid any in the api package (3 pull requests, 3 findings)" in report
