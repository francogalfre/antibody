from pathlib import Path

from antibody.contracts.finding.enums import FindingSource
from antibody.github.collect.schema import Comment, ReviewThread
from antibody.sources.candidate.comment import build_comment_candidate
from antibody.sources.candidate.thread import build_thread_candidate
from antibody.sources.coderabbit.parse import parse_coderabbit_comment

REPOSITORY = "acme/widgets"


def load_thread() -> ReviewThread:
    return ReviewThread.model_validate_json(Path(__file__).with_name("thread.json").read_text())


def test_inline_comment_becomes_a_finding_with_its_location() -> None:
    candidate = build_thread_candidate(7, load_thread())
    assert candidate is not None

    finding = parse_coderabbit_comment(candidate, REPOSITORY)

    assert finding is not None
    assert finding.source is FindingSource.CODERABBIT
    assert finding.path == "src/cart/total.test.js"
    assert finding.line == 345
    assert finding.pull_request_number == 7


def test_body_is_the_complaint_without_boilerplate() -> None:
    candidate = build_thread_candidate(7, load_thread())
    assert candidate is not None

    finding = parse_coderabbit_comment(candidate, REPOSITORY)

    assert finding is not None
    assert finding.body.startswith("**The FIFO test needs a POSIX guard before it can run")
    assert finding.body.endswith("keep the other bounded-read tests running on every platform:")

    for noise in ("<details", "<picture", "<!--", "Prompt for AI", "Also applies to", "Source:"):
        assert noise not in finding.body


def test_walkthrough_comment_is_not_a_finding() -> None:
    comment = Comment.model_validate_json(Path(__file__).with_name("summary.json").read_text())
    candidate = build_comment_candidate(7, comment)
    assert candidate is not None

    assert parse_coderabbit_comment(candidate, REPOSITORY) is None
