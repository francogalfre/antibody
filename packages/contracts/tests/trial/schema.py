import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.trial.schema import JudgeVerdict, TrialResult


def build_trial_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    payload: dict[str, JsonValue] = {
        "group_fingerprint": "abc",
        "agent": "claude_code",
        "task_pull_request_number": 7,
        "repeated_without_patch_count": 3,
        "repeated_with_patch_count": 0,
        "verdicts": [],
    }

    return payload | overrides


def test_counts_within_runs_are_accepted() -> None:
    trial = TrialResult.model_validate(build_trial_payload())

    assert trial.runs_per_side == 3


def test_count_above_runs_is_rejected() -> None:
    with pytest.raises(ValidationError):
        TrialResult.model_validate(build_trial_payload(repeated_without_patch_count=4))


def test_undetermined_counts_default_to_zero() -> None:
    trial = TrialResult.model_validate(build_trial_payload())

    assert trial.undetermined_without_patch_count == 0
    assert trial.undetermined_with_patch_count == 0


def test_repeated_and_undetermined_counts_within_runs_are_accepted() -> None:
    payload = build_trial_payload(
        repeated_without_patch_count=2,
        undetermined_without_patch_count=1,
        repeated_with_patch_count=0,
        undetermined_with_patch_count=3,
    )

    assert TrialResult.model_validate(payload).undetermined_with_patch_count == 3


def test_repeated_plus_undetermined_above_runs_is_rejected() -> None:
    payload = build_trial_payload(
        repeated_without_patch_count=2, undetermined_without_patch_count=2
    )

    with pytest.raises(ValidationError):
        TrialResult.model_validate(payload)


def test_an_undetermined_verdict_has_no_repeat_answer() -> None:
    verdict = JudgeVerdict.model_validate(
        {"is_problem_repeated": None, "method": "undetermined", "explanation": "No check."}
    )

    assert verdict.is_problem_repeated is None


@pytest.mark.parametrize(
    "payload",
    [
        {"is_problem_repeated": True, "method": "undetermined", "explanation": "x"},
        {"is_problem_repeated": None, "method": "lint_rule", "explanation": "x"},
    ],
)
def test_a_verdict_with_a_mismatched_answer_is_rejected(
    payload: dict[str, str | bool | None],
) -> None:
    with pytest.raises(ValidationError):
        JudgeVerdict.model_validate(payload)
