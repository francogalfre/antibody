from pathlib import Path

from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.steps.collect.run import run_collect_step
from antibody.action.testing.builders import NOW, build_context
from antibody.action.testing.client import FakeGitHubClient
from antibody.github.collect.schema import (
    Actor,
    Comment,
    Connection,
    PullRequestAuthorship,
    PullRequestIssueComments,
)
from antibody.github.pullrequests.schema import PullRequestSummary

COMMENT = Comment(
    id="c1",
    author=Actor.model_validate({"login": "maintainer", "__typename": "User"}),
    author_association="MEMBER",
    body="Please stop using any in the api package.",
    created_at=NOW,
    url="https://github.com/acme/widgets/pull/1#c1",
)
IGNORED_COMMENT = COMMENT.model_copy(
    update={"id": "c2", "author": Actor.model_validate({"login": "noisy", "__typename": "User"})}
)


async def test_collect_drops_ignored_authors_and_writes_the_artifact(tmp_path: Path) -> None:
    (tmp_path / ".antibody").mkdir()
    (tmp_path / ".antibody" / "config.yml").write_text("ignored_authors: [noisy]\n")
    pull_request = PullRequestIssueComments(
        number=1,
        url="https://github.com/acme/widgets/pull/1",
        updated_at=NOW,
        comments=Connection[Comment](nodes=(COMMENT, IGNORED_COMMENT)),
    )
    client = FakeGitHubClient(comments=(pull_request,))

    await run_collect_step(build_context(tmp_path), client)

    collected = read_artifact(tmp_path, FINDINGS_FILE_NAME, CollectedFindings)
    assert [finding.author_login for finding in collected.findings] == ["maintainer"]
    assert collected.ignored_author_count == 1
    assert collected.open_pull_request_count == 0
    assert collected.collected_until == NOW


def build_summary(number: int, *, is_merged: bool) -> PullRequestSummary:
    return PullRequestSummary(
        number=number,
        title=f"Antibody: topic {number}",
        url=f"https://github.com/acme/widgets/pull/{number}",
        head_branch=f"antibody/topic-{number}",
        head_repository="acme/widgets",
        base_repository="acme/widgets",
        author_login="github-actions[bot]",
        label_names=(),
        created_at=NOW,
        updated_at=NOW,
        closed_at=NOW,
        merged_at=NOW if is_merged else None,
    )


async def test_collect_stores_rejected_titles_and_merged_branches(tmp_path: Path) -> None:
    client = FakeGitHubClient(
        rejected_pull_requests=(build_summary(5, is_merged=False),),
        merged_pull_requests=(build_summary(6, is_merged=True),),
    )

    collected = await run_collect_step(build_context(tmp_path), client)

    assert collected.rejected_pull_request_titles == ("Antibody: topic 5",)
    assert [(item.branch_name, item.merged_at) for item in collected.merged_pull_requests] == [
        ("antibody/topic-6", NOW)
    ]


async def test_collect_reads_one_kind_after_the_other_never_together(tmp_path: Path) -> None:
    client = FakeGitHubClient()

    await run_collect_step(build_context(tmp_path), client)

    kinds = [call.split()[0] for call in client.read_calls]
    assert kinds[0] == "state"
    assert kinds[1:5] == ["threads", "reviews", "comments", "checks"]


async def test_collect_flags_findings_of_agent_authored_pull_requests(tmp_path: Path) -> None:
    pull_request = PullRequestIssueComments(
        number=1,
        url="https://github.com/acme/widgets/pull/1",
        updated_at=NOW,
        comments=Connection[Comment](nodes=(COMMENT,)),
    )
    authorship = PullRequestAuthorship(
        pull_request_number=1, author_login="copilot-swe-agent", commit_messages=()
    )
    client = FakeGitHubClient(comments=(pull_request,), authorships=(authorship,))

    collected = await run_collect_step(build_context(tmp_path), client)

    assert [finding.is_agent_authored for finding in collected.findings] == [True]
    assert client.read_calls[5].startswith("authorship")
