from pathlib import Path

from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.steps.collect.run import run_collect_step
from antibody.action.testing.builders import NOW, build_context
from antibody.action.testing.client import FakeGitHubClient
from antibody.github.collect.schema import Actor, Comment, Connection, PullRequestIssueComments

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
    assert collected.open_pull_request_count == 0
    assert collected.collected_until == NOW
