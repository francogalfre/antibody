import pytest

from antibody.github.state.errors import StateTooLargeError
from antibody.github.state.limits import MAXIMUM_STATE_BYTES
from antibody.github.state.read import read_state_text
from antibody.github.state.schema import StateWrite
from antibody.github.state.write import write_state_text
from antibody.github.testing.fake import FakeFileTransport, FakeRestTransport

REPOSITORY = "acme/widgets"


def build_write(text: str = "{}", *, is_dry_run: bool = False) -> StateWrite:
    return StateWrite(repository=REPOSITORY, text=text, is_dry_run=is_dry_run)


async def test_the_first_write_creates_an_orphan_branch_with_a_root_commit() -> None:
    transport = FakeRestTransport(missing_branch_names=("antibody/state",))

    sha = await write_state_text(transport, build_write())

    assert sha == "new-commit-sha"
    assert transport.operations == [
        "find_branch_head_sha:acme/widgets:antibody/state",
        "create_tree:None:1",
        "create_commit:new-tree-sha:None",
        "create_branch_reference:antibody/state",
    ]
    assert [change.path for change in transport.committed_files[0]] == ["state.json"]


async def test_a_later_write_commits_on_top_of_the_branch_head() -> None:
    transport = FakeRestTransport()

    await write_state_text(transport, build_write())

    assert transport.operations == [
        "find_branch_head_sha:acme/widgets:antibody/state",
        "read_commit_tree_sha:acme/widgets:head-sha",
        "create_tree:base-tree-sha:1",
        "create_commit:new-tree-sha:head-sha",
        "move_branch_reference:new-commit-sha",
    ]


async def test_a_dry_run_writes_nothing() -> None:
    transport = FakeRestTransport()

    sha = await write_state_text(transport, build_write(is_dry_run=True))

    assert sha is None
    assert transport.operations == []


async def test_a_state_over_the_cap_is_refused_before_any_call() -> None:
    transport = FakeRestTransport()

    with pytest.raises(StateTooLargeError):
        await write_state_text(transport, build_write("x" * (MAXIMUM_STATE_BYTES + 1)))

    assert transport.operations == []


async def test_a_missing_state_branch_reads_as_none() -> None:
    transport = FakeFileTransport((), {})

    assert await read_state_text(transport, REPOSITORY) is None
    assert transport.operations == ["read_branch_file_text:acme/widgets:antibody/state:state.json"]


async def test_a_stored_state_is_read_from_the_state_branch() -> None:
    transport = FakeFileTransport((), {"antibody/state:state.json": '{"version": 1}'})

    assert await read_state_text(transport, REPOSITORY) == '{"version": 1}'
