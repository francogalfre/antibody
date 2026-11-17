from pathlib import Path

from pydantic import TypeAdapter

from antibody.contracts.finding.enums import FindingSource
from antibody.github.collect.schema import Comment, ReviewThread
from antibody.sources.candidate.comment import build_comment_candidate
from antibody.sources.candidate.schema import Candidate
from antibody.sources.candidate.thread import build_thread_candidate
from antibody.sources.humans.parse import parse_human_comment

REPOSITORY = "acme/widgets"


def load_comment_candidates() -> list[Candidate]:
    text = Path(__file__).with_name("comments.json").read_text()
    comments = TypeAdapter(list[Comment]).validate_json(text)
    candidates = (build_comment_candidate(11, comment) for comment in comments)

    return [candidate for candidate in candidates if candidate is not None]


def test_thread_root_becomes_a_finding_and_replies_are_ignored() -> None:
    thread = ReviewThread.model_validate_json(Path(__file__).with_name("thread.json").read_text())
    candidate = build_thread_candidate(11, thread)
    assert candidate is not None

    finding = parse_human_comment(candidate, REPOSITORY)

    assert finding is not None
    assert finding.source is FindingSource.HUMAN
    assert finding.author_login == "maintainer-one"
    assert finding.body.startswith("We never log inside the pricing module")


def test_approval_one_liner_is_not_a_finding() -> None:
    candidates = load_comment_candidates()

    assert parse_human_comment(candidates[0], REPOSITORY) is None


def test_command_that_summons_a_bot_is_not_a_finding() -> None:
    candidates = load_comment_candidates()

    assert parse_human_comment(candidates[1], REPOSITORY) is None
