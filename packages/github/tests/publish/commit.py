from antibody.github.publish.commit import commit_files
from antibody.github.publish.schema import CommitRequest, FileChange
from antibody.github.testing.fake import FakeRestTransport


def build_request(*, is_dry_run: bool) -> CommitRequest:
    return CommitRequest(
        repository="acme/widgets",
        branch_name="antibody/rule",
        message="docs: add a review rule",
        files=(
            FileChange(path=".agents/rules/cart.md", content="Guard empty carts."),
            FileChange(path=".agents/rules/old.md", content=None),
        ),
        is_dry_run=is_dry_run,
    )


async def test_dry_run_commits_nothing() -> None:
    transport = FakeRestTransport()

    sha = await commit_files(transport, build_request(is_dry_run=True))

    assert sha is None
    assert transport.operations == []


async def test_commit_is_built_on_the_branch_head_and_moves_the_branch() -> None:
    transport = FakeRestTransport()

    sha = await commit_files(transport, build_request(is_dry_run=False))

    assert sha == "new-commit-sha"
    assert transport.operations == [
        "read_branch_head_sha:acme/widgets:antibody/rule",
        "read_commit_tree_sha:acme/widgets:head-sha",
        "create_tree:base-tree-sha:2",
        "create_commit:new-tree-sha:head-sha",
        "move_branch_reference:new-commit-sha",
    ]
