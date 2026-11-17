from antibody.github.publish.branch import create_branch
from antibody.github.publish.schema import BranchRequest
from antibody.github.testing.fake import FakeRestTransport


def build_request(*, is_dry_run: bool) -> BranchRequest:
    return BranchRequest(
        repository="acme/widgets",
        branch_name="antibody/rule",
        base_branch="main",
        is_dry_run=is_dry_run,
    )


async def test_dry_run_creates_nothing() -> None:
    transport = FakeRestTransport()

    sha = await create_branch(transport, build_request(is_dry_run=True))

    assert sha is None
    assert transport.operations == []


async def test_branch_starts_at_the_base_branch_head() -> None:
    transport = FakeRestTransport()

    sha = await create_branch(transport, build_request(is_dry_run=False))

    assert sha == "head-sha"

    assert transport.operations == [
        "read_branch_head_sha:acme/widgets:main",
        "create_branch_reference:antibody/rule",
    ]
