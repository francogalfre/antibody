from datetime import UTC, datetime

from antibody.action.testing.builders import COMMENT_BODY, build_finding, build_group, build_patch
from antibody.action.writer.schema import BodyInput, Reading
from antibody.action.writer.unaddressed import render_unaddressed
from antibody.contracts.finding.schema import Finding

REPOSITORY = "acme/widgets"
START = datetime(2026, 8, 26, tzinfo=UTC)
END = datetime(2026, 11, 24, tzinfo=UTC)


def build_reading(findings: tuple[Finding, ...]) -> Reading:
    return Reading(
        findings=findings,
        lookback_in_days=90,
        window_start=START,
        window_end=END,
        scanned_pull_request_count=5,
        minimum_pull_requests_per_group=2,
    )


def build_body_input(findings: tuple[Finding, ...]) -> BodyInput:
    group = build_group((11, 12))

    return BodyInput(
        repository=REPOSITORY,
        patch=build_patch(("AGENTS.md",), group),
        group=None,
        cost_in_dollars=0.03,
        trial=None,
        reading=build_reading(findings),
    )


def test_comment_on_product_code_is_marked_outside_the_harness() -> None:
    finding = build_finding("relay", 3).model_copy(update={"path": "apps/relay/main.go"})

    table = render_unaddressed(build_body_input((finding,)))

    assert "`apps/relay/main.go`" in table
    assert "Outside the harness" in table
    assert finding.url in table


def test_comment_without_a_file_is_marked_as_not_actionable() -> None:
    finding = build_finding("general", 4)

    assert "No file path" in render_unaddressed(build_body_input((finding,)))


def test_comment_on_a_harness_file_is_marked_as_not_repeated() -> None:
    finding = build_finding("agents", 5).model_copy(update={"path": "AGENTS.md"})

    table = render_unaddressed(build_body_input((finding,)))

    assert "did not repeat" in table


def test_comment_covered_by_the_change_is_left_out() -> None:
    group = build_group((11, 12))
    covered = group.findings[0]
    other = build_finding("other", 13).model_copy(update={"path": "apps/relay/main.go"})
    body_input = BodyInput(
        repository=REPOSITORY,
        patch=build_patch(("AGENTS.md",), group),
        group=group,
        cost_in_dollars=0.03,
        trial=None,
        reading=build_reading((covered, other)),
    )

    table = render_unaddressed(body_input)

    assert covered.url not in table
    assert other.url in table


def test_comment_text_is_never_published() -> None:
    finding = build_finding("text", 6).model_copy(update={"path": "apps/relay/main.go"})

    assert COMMENT_BODY not in render_unaddressed(build_body_input((finding,)))


def test_no_comments_says_nothing_is_left() -> None:
    assert "covered by this change" in render_unaddressed(build_body_input(()))
