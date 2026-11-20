from pathlib import Path

from antibody.contracts.finding.enums import FindingSource
from antibody.github.collect.schema import Review, ReviewThread
from antibody.sources.candidate.review import build_review_candidate
from antibody.sources.candidate.thread import build_thread_candidate
from antibody.sources.greptile.parse import parse_greptile_comment

REPOSITORY = "acme/widgets"


def test_inline_comment_loses_the_category_prefix_and_footer() -> None:
    thread = ReviewThread.model_validate_json(Path(__file__).with_name("thread.json").read_text())
    candidate = build_thread_candidate(8, thread)
    assert candidate is not None

    finding = parse_greptile_comment(candidate, REPOSITORY)

    assert finding is not None
    assert finding.source is FindingSource.GREPTILE
    assert finding.body.startswith("`apply_discount` rounds before summing")

    for noise in ("logic:", "Fix in Cursor", "Note: If this", "Last reviewed", "<details"):
        assert noise not in finding.body


def test_review_summary_is_not_a_finding() -> None:
    review = Review.model_validate_json(Path(__file__).with_name("summary.json").read_text())
    candidate = build_review_candidate(8, review)
    assert candidate is not None

    assert parse_greptile_comment(candidate, REPOSITORY) is None
