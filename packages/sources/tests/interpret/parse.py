from pathlib import Path

from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Finding
from antibody.contracts.harness.enums import HarnessLayer
from antibody.github.collect.schema import PullRequestFailedChecks, ReviewThread
from antibody.sources.bot.parse import parse_bot_comment
from antibody.sources.candidate.annotation import build_failed_check_candidates
from antibody.sources.candidate.thread import build_thread_candidate
from antibody.sources.ci.interpret import interpret_check_failure_body
from antibody.sources.ci.parse import parse_check_failure
from antibody.sources.coderabbit.parse import parse_coderabbit_comment
from antibody.sources.copilot.parse import parse_copilot_comment
from antibody.sources.dispatch.registry import Parser
from antibody.sources.greptile.parse import parse_greptile_comment
from antibody.sources.humans.parse import parse_human_comment
from antibody.sources.interpret.complete import is_interpretation_complete

REPOSITORY = "acme/widgets"
TESTS = Path(__file__).parent.parent


def load_finding(folder: str, parse: Parser) -> Finding:
    thread = ReviewThread.model_validate_json((TESTS / folder / "thread.json").read_text())
    candidate = build_thread_candidate(7, thread)
    assert candidate is not None
    finding = parse(candidate, REPOSITORY)
    assert finding is not None

    return finding


def test_coderabbit_label_and_headline_become_the_interpretation() -> None:
    finding = load_finding("coderabbit", parse_coderabbit_comment)

    assert finding.interpretation is not None
    assert (
        finding.interpretation.problem
        == "The FIFO test needs a POSIX guard before it can run on Windows."
    )
    assert finding.interpretation.severity is Severity.MEDIUM
    assert is_interpretation_complete(finding)


def test_greptile_category_gives_severity_and_first_sentence() -> None:
    finding = load_finding("greptile", parse_greptile_comment)

    assert finding.interpretation is not None
    assert finding.interpretation.severity is Severity.HIGH
    assert finding.interpretation.problem.startswith("apply_discount rounds before summing")
    assert finding.interpretation.problem.endswith("loses cents.")


def test_bugbot_title_and_severity_become_the_interpretation() -> None:
    finding = load_finding("bugbot", parse_bot_comment)

    assert finding.interpretation is not None
    assert finding.interpretation.problem == "Discount applied twice on reorder"
    assert finding.interpretation.severity is Severity.HIGH


def test_unlabeled_text_needs_the_reader() -> None:
    copilot = load_finding("copilot", parse_copilot_comment)
    other_bot = load_finding("bot", parse_bot_comment)
    human = load_finding("humans", parse_human_comment)

    assert not any(is_interpretation_complete(finding) for finding in (copilot, other_bot, human))


def test_lint_rule_identifier_gives_a_lint_interpretation() -> None:
    text = (TESTS / "ci" / "failed.json").read_text()
    candidates = build_failed_check_candidates((PullRequestFailedChecks.model_validate_json(text),))
    findings = [parse_check_failure(candidate, REPOSITORY) for candidate in candidates]

    assert findings[0] is not None
    assert findings[0].interpretation is not None
    assert findings[0].interpretation.problem == "Ruff: E501 line too long (120 > 100 characters)"
    assert findings[0].interpretation.suggested_layer is HarnessLayer.LINT_AND_FORMAT
    assert findings[0].interpretation.severity is Severity.HIGH
    assert findings[1] is not None
    assert not is_interpretation_complete(findings[1])


def test_rule_identifier_styles_are_recognized() -> None:
    clippy = interpret_check_failure_body("clippy::unwrap_used: used `unwrap()` on a `Result`")
    eslint = interpret_check_failure_body(
        "Unexpected any. Specify a different type no-explicit-any"
    )
    analyzer = interpret_check_failure_body("SA1019: 'Foo' is deprecated")
    type_error = interpret_check_failure_body("src/a.ts(3,1): error TS2345: Argument mismatch")

    assert clippy is not None
    assert eslint is not None
    assert analyzer is not None
    assert type_error is not None
    assert type_error.suggested_layer is HarnessLayer.TYPES_AND_STRUCTURE
    assert analyzer.suggested_layer is HarnessLayer.LINT_AND_FORMAT


def test_failure_without_rule_identifier_is_not_interpreted() -> None:
    assert interpret_check_failure_body("The job exceeded the maximum execution time.") is None
