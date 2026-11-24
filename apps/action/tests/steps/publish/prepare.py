from datetime import UTC, datetime

from antibody.action.steps.publish.prepare import build_body_input
from antibody.action.testing.builders import build_bundle, build_group, build_patch
from antibody.action.writer.schema import Reading


def test_the_body_input_carries_the_reading_of_the_bundle() -> None:
    reading = Reading(
        findings=(),
        lookback_in_days=90,
        window_start=datetime(2026, 8, 26, tzinfo=UTC),
        window_end=datetime(2026, 11, 24, tzinfo=UTC),
        scanned_pull_request_count=4,
        ignored_author_count=3,
        minimum_pull_requests_per_group=2,
    )
    group = build_group((1, 2, 3))
    patch = build_patch(("AGENTS.md",), group)
    bundle = build_bundle((patch,), (group,))

    body_input = build_body_input(patch, bundle.report, (), reading)

    assert body_input.reading == reading
    assert build_body_input(patch, bundle.report, ()).reading is None
