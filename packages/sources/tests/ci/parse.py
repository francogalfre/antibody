from pathlib import Path

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.github.collect.schema import PullRequestFailedChecks
from antibody.sources.candidate.annotation import build_failed_check_candidates
from antibody.sources.ci.parse import parse_check_failure

REPOSITORY = "acme/widgets"


def load_findings() -> list[tuple[str, str | None, int | None, str]]:
    text = Path(__file__).with_name("failed.json").read_text()
    pull_request = PullRequestFailedChecks.model_validate_json(text)
    candidates = build_failed_check_candidates((pull_request,))
    findings = [parse_check_failure(candidate, REPOSITORY) for candidate in candidates]

    return [
        (finding.author_login, finding.path, finding.line, finding.body)
        for finding in findings
        if finding is not None
    ]


def test_failure_annotation_keeps_location_and_log_excerpt() -> None:
    check_name, path, line, body = load_findings()[0]

    assert (check_name, path, line) == ("lint", "src/cart/total.py", 41)
    assert body.startswith("Ruff: E501 line too long")
    assert "Found 2 errors in <module> scope." in body


def test_notice_annotations_are_not_failures() -> None:
    findings = load_findings()

    assert [check_name for check_name, _, _, _ in findings] == ["lint", "build"]


def test_check_without_annotations_uses_its_summary() -> None:
    _, path, line, body = load_findings()[1]

    assert (path, line) == (None, None)
    assert body == "The job exceeded the maximum execution time of 30 minutes.\nJob: build"


def test_finding_origin_and_source_are_ci() -> None:
    text = Path(__file__).with_name("failed.json").read_text()
    candidates = build_failed_check_candidates((PullRequestFailedChecks.model_validate_json(text),))

    finding = parse_check_failure(candidates[0], REPOSITORY)

    assert finding is not None
    assert finding.source is FindingSource.CI
    assert finding.origin is FindingOrigin.CHECK_ANNOTATION
    assert finding.url == "https://github.com/acme/widgets/actions/runs/1/job/2"
