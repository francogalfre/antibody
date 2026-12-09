from antibody.github.collect.schema import PullRequestFailedChecks
from antibody.sources.candidate.annotation import build_failed_check_candidates
from antibody.sources.ci.noise import is_environment_noise

DEPRECATION_MESSAGE = (
    "Node.js 20 actions are deprecated. Please update the following actions to use Node.js 24"
)


def build_annotation(path: str, message: str, level: str) -> dict[str, object]:
    return {
        "path": path,
        "message": message,
        "title": None,
        "annotationLevel": level,
        "location": {"start": {"line": 1}},
    }


def build_check_run(name: str, annotations: list[dict[str, object]]) -> dict[str, object]:
    return {
        "id": f"run-{name}",
        "name": name,
        "conclusion": "FAILURE",
        "detailsUrl": None,
        "summary": None,
        "text": None,
        "completedAt": "2026-11-12T09:00:00Z",
        "annotations": {"nodes": annotations},
    }


def list_bodies(check_runs: list[dict[str, object]]) -> list[str]:
    pull_request = PullRequestFailedChecks.model_validate(
        {
            "number": 1,
            "url": "https://example.test/acme/widgets/pull/1",
            "updatedAt": "2026-11-12T10:00:00Z",
            "checkRuns": check_runs,
        }
    )

    return [candidate.body for candidate in build_failed_check_candidates((pull_request,))]


def test_deprecation_annotation_on_a_workflow_file_is_dropped() -> None:
    annotation = build_annotation(".github", DEPRECATION_MESSAGE, "WARNING")

    assert list_bodies([build_check_run("lint", [annotation])]) == []


def test_failure_level_deprecation_on_a_workflow_file_is_dropped() -> None:
    annotation = build_annotation(".github/workflows/ci.yml", DEPRECATION_MESSAGE, "FAILURE")

    assert list_bodies([build_check_run("build", [annotation])]) == []


def test_warning_from_a_non_analysis_check_is_dropped() -> None:
    annotation = build_annotation("src/app.py", "Something odd", "WARNING")

    assert list_bodies([build_check_run("deploy", [annotation])]) == []


def test_warning_from_a_lint_check_is_kept() -> None:
    annotation = build_annotation("src/app.py", "no-unused-vars: x is unused", "WARNING")

    assert list_bodies([build_check_run("eslint", [annotation])]) == [
        "no-unused-vars: x is unused\nJob: eslint"
    ]


def test_deprecation_text_on_a_source_file_is_not_noise() -> None:
    assert not is_environment_noise("set-output command is deprecated", "src/app.py")
