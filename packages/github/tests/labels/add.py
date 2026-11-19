from antibody.github.labels.add import add_label
from antibody.github.labels.schema import LabelRequest
from antibody.github.testing.fake import FakePullRequestTransport


def build_request(*, is_dry_run: bool, label_name: str = "antibody: sensitive") -> LabelRequest:
    return LabelRequest(
        repository="acme/widgets",
        pull_request_number=7,
        label_name=label_name,
        is_dry_run=is_dry_run,
    )


async def test_dry_run_adds_nothing() -> None:
    transport = FakePullRequestTransport({})

    was_added = await add_label(transport, build_request(is_dry_run=True))

    assert was_added is False
    assert transport.operations == []


async def test_missing_label_is_created_before_it_is_attached() -> None:
    transport = FakePullRequestTransport({})

    was_added = await add_label(transport, build_request(is_dry_run=False))

    assert was_added is True
    assert transport.operations == [
        "has_label:acme/widgets:antibody: sensitive",
        "create_label:antibody: sensitive:dc2626",
        "attach_label:7:antibody: sensitive",
    ]


async def test_existing_label_is_only_attached() -> None:
    transport = FakePullRequestTransport({}, existing_label_names=["antibody"])

    await add_label(transport, build_request(is_dry_run=False, label_name="antibody"))

    assert transport.operations == [
        "has_label:acme/widgets:antibody",
        "attach_label:7:antibody",
    ]
