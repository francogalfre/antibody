from pathlib import Path

from antibody.contracts.finding.enums import FindingSource
from antibody.github.collect.schema import Review, ReviewThread
from antibody.sources.candidate.review import build_review_candidate
from antibody.sources.candidate.thread import build_thread_candidate
from antibody.sources.copilot.parse import parse_copilot_comment

REPOSITORY = "acme/widgets"


def test_inline_comment_keeps_the_sentence_and_drops_the_suggestion_block() -> None:
    thread = ReviewThread.model_validate_json(Path(__file__).with_name("thread.json").read_text())
    candidate = build_thread_candidate(9, thread)
    assert candidate is not None

    finding = parse_copilot_comment(candidate, REPOSITORY)

    assert finding is not None
    assert finding.source is FindingSource.COPILOT
    assert finding.body.startswith("Putting the approval reply in the same code block")
    assert "suggestion" not in finding.body
    assert finding.path == "docs/guide.md"


def test_review_overview_is_not_a_finding() -> None:
    review = Review.model_validate_json(Path(__file__).with_name("review.json").read_text())
    candidate = build_review_candidate(9, review)
    assert candidate is not None

    assert parse_copilot_comment(candidate, REPOSITORY) is None
