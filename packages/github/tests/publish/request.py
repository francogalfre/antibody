from antibody.github.publish.request import open_pull_request
from antibody.github.publish.schema import PullRequestRequest
from antibody.github.testing.fake import FakeRestTransport


def build_request(*, is_dry_run: bool) -> PullRequestRequest:
    return PullRequestRequest(
        repository="acme/widgets",
        title="Add a review rule",
        body="Evidence links.",
        head_branch="antibody/rule",
        base_branch="main",
        is_dry_run=is_dry_run,
    )


async def test_dry_run_opens_nothing() -> None:
    transport = FakeRestTransport()

    opened = await open_pull_request(transport, build_request(is_dry_run=True))

    assert opened is None
    assert transport.operations == []


async def test_real_run_opens_the_pull_request() -> None:
    transport = FakeRestTransport()

    opened = await open_pull_request(transport, build_request(is_dry_run=False))

    assert opened is not None
    assert opened.url == "https://github.com/acme/widgets/pull/1"
    assert transport.operations == ["create_pull_request:antibody/rule"]
