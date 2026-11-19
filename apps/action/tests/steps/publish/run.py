from pathlib import Path

from antibody.action.artifact.paths import PATCH_FILE_NAME
from antibody.action.artifact.write import write_artifact
from antibody.action.steps.publish.run import run_publish_step
from antibody.action.testing.builders import (
    COMMENT_BODY,
    build_bundle,
    build_context,
    build_group,
    build_patch,
)
from antibody.action.testing.client import FakeGitHubClient
from antibody.action.testing.transport import FakeHttpTransport
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch

GROUP = build_group((1, 2, 3))


def prepare_checkout(directory: Path, patches: tuple[Patch, ...], *, is_dry_run: bool) -> None:
    write_artifact(directory, PATCH_FILE_NAME, build_bundle(patches, (GROUP,)))
    (directory / ".antibody").mkdir(exist_ok=True)
    (directory / ".antibody" / "config.yml").write_text(f"is_dry_run: {str(is_dry_run).lower()}\n")


async def test_dry_run_never_calls_a_write_method(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, (build_patch(("AGENTS.md",), GROUP),), is_dry_run=False)
    client = FakeGitHubClient()
    transport = FakeHttpTransport()

    outcome = await run_publish_step(build_context(tmp_path), client, transport, is_dry_run=True)

    assert client.write_calls == []
    assert transport.requests == []
    assert len(outcome.pull_requests) == 1
    assert outcome.pull_requests[0].url is None


async def test_configuration_dry_run_also_blocks_writes(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, (build_patch(("AGENTS.md",), GROUP),), is_dry_run=True)
    client = FakeGitHubClient()

    await run_publish_step(build_context(tmp_path), client, FakeHttpTransport(), is_dry_run=False)

    assert client.write_calls == []


async def test_real_run_opens_one_labeled_pull_request_with_the_state(tmp_path: Path) -> None:
    prepare_checkout(tmp_path, (build_patch(("AGENTS.md",), GROUP),), is_dry_run=False)
    client = FakeGitHubClient()

    outcome = await run_publish_step(
        build_context(tmp_path), client, FakeHttpTransport(), is_dry_run=False
    )

    request = client.pull_request_requests[0]
    committed_paths = [change.path for change in client.commit_requests[0].files]
    assert client.write_calls == [
        "create_branch",
        "commit_files",
        "open_pull_request",
        "add_label antibody",
    ]
    assert request.head_branch == "antibody/stop-any-in-the-api"
    assert committed_paths == ["AGENTS.md", ".antibody/state.json"]
    assert COMMENT_BODY not in request.body
    assert outcome.report.outcomes == ()


async def test_forbidden_path_is_refused_even_when_the_patch_claims_standard(
    tmp_path: Path,
) -> None:
    forbidden = build_patch(("src/main.py",), GROUP, RiskTier.STANDARD)
    prepare_checkout(tmp_path, (forbidden,), is_dry_run=False)
    client = FakeGitHubClient()

    outcome = await run_publish_step(
        build_context(tmp_path), client, FakeHttpTransport(), is_dry_run=False
    )

    assert client.write_calls == []
    assert len(outcome.refused) == 1
    assert outcome.pull_requests == ()


async def test_sensitive_patch_gets_the_sensitive_label(tmp_path: Path) -> None:
    patch = build_patch(("lefthook.yml",), GROUP, RiskTier.SENSITIVE)
    prepare_checkout(tmp_path, (patch,), is_dry_run=False)
    client = FakeGitHubClient()

    outcome = await run_publish_step(
        build_context(tmp_path), client, FakeHttpTransport(), is_dry_run=False
    )

    assert outcome.pull_requests[0].label_names == ("antibody", "antibody: sensitive")
    assert client.write_calls[-2:] == ["add_label antibody", "add_label antibody: sensitive"]
