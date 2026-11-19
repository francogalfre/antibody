import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.trial.schema import TrialResult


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
