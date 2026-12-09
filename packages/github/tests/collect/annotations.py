import json
from datetime import UTC, datetime
from pathlib import Path

from antibody.github.collect.annotations import collect_failed_annotations
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 11, 5, tzinfo=UTC)


def load_page() -> JsonObject:
    return json.loads(Path(__file__).with_name("annotations.json").read_text())


async def test_only_failed_check_runs_are_kept() -> None:
    transport = FakeGraphQLTransport([load_page()])

    pull_requests = await collect_failed_annotations(transport, "acme/widgets", SINCE)

    assert [check_run.name for check_run in pull_requests[0].check_runs] == ["lint"]


async def test_annotation_location_and_log_excerpt_are_kept() -> None:
    transport = FakeGraphQLTransport([load_page()])

    pull_requests = await collect_failed_annotations(transport, "acme/widgets", SINCE)

    check_run = pull_requests[0].check_runs[0]
    annotation = check_run.annotations.nodes[0]
    assert annotation.location is not None
    assert annotation.location.start.line == 41
    assert check_run.text is not None
    assert "E501" in check_run.text


async def test_workflow_name_and_failed_step_reach_the_check_run() -> None:
    transport = FakeGraphQLTransport([load_page()])

    pull_requests = await collect_failed_annotations(transport, "acme/widgets", SINCE)

    check_run = pull_requests[0].check_runs[0]
    assert check_run.workflow_name == "ci"
    assert [step.name for step in check_run.steps.nodes] == ["Run ruff"]
