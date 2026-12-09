from collections.abc import Mapping, Sequence

from antibody.github.collect.schema import CheckRun
from antibody.sources.candidate.annotation import list_failure_descriptions

GENERIC_MESSAGE = "Process completed with exit code 1."


def build_check_run(
    steps: Sequence[Mapping[str, object]], text: str | None, workflow_name: str | None
) -> CheckRun:
    return CheckRun.model_validate(
        {
            "id": "run-one",
            "name": "test",
            "conclusion": "FAILURE",
            "detailsUrl": None,
            "summary": None,
            "text": text,
            "workflowName": workflow_name,
            "completedAt": "2026-11-12T09:00:00Z",
            "steps": {"nodes": list(steps)},
            "annotations": {
                "nodes": [
                    {
                        "path": ".github",
                        "message": GENERIC_MESSAGE,
                        "title": None,
                        "annotationLevel": "FAILURE",
                        "location": {"start": {"line": 12}},
                    }
                ]
            },
        }
    )


FAILED_STEP = {"name": "Run bun test", "number": 4, "conclusion": "FAILURE"}
SUCCESS_STEP = {"name": "Set up job", "number": 1, "conclusion": "SUCCESS"}


def test_generic_exit_code_names_the_workflow_job_and_failed_step() -> None:
    check_run = build_check_run([SUCCESS_STEP, FAILED_STEP], None, "ci")

    body, path, line = list_failure_descriptions(check_run)[0]

    assert body == f"{GENERIC_MESSAGE}\nWorkflow: ci, job: test, failed step: Run bun test"
    assert (path, line) == (None, None)


def test_error_lines_of_the_job_output_travel_with_the_failure() -> None:
    text = "\n".join(
        [
            "2026-11-12T09:00:00.0000000Z running 12 tests",
            "2026-11-12T09:00:01.0000000Z error: expected 3 received 4",
            "2026-11-12T09:00:01.0000000Z Process completed with exit code 1.",
        ]
    )
    check_run = build_check_run([FAILED_STEP], text, None)

    body, _, _ = list_failure_descriptions(check_run)[0]

    assert body.endswith("error: expected 3 received 4")
    assert body.count("exit code") == 1


def test_generic_exit_code_without_step_or_error_is_dropped() -> None:
    check_run = build_check_run([SUCCESS_STEP], None, "ci")

    assert list_failure_descriptions(check_run) == ()
