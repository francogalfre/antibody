import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.case.schema import CaseFile


def build_case_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    payload: dict[str, JsonValue] = {
        "repository": "owner/name",
        "mode": "improvement",
        "supported_agents": ["claude_code"],
        "group": None,
        "audit": None,
        "harness_files": [],
        "memory": {"sections": []},
    }

    return payload | overrides


def test_improvement_without_group_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CaseFile.model_validate(build_case_payload())


def test_vaccine_without_audit_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CaseFile.model_validate(build_case_payload(mode="initial_vaccine"))


def test_vaccine_with_audit_is_accepted() -> None:
    audit: JsonValue = {
        "repository": "owner/name",
        "detected_tools": [],
        "harness_paths": [],
        "checks": [],
        "score": 40,
    }

    case_file = CaseFile.model_validate(build_case_payload(mode="initial_vaccine", audit=audit))

    assert case_file.audit is not None


def test_upkeep_without_audit_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CaseFile.model_validate(build_case_payload(mode="upkeep"))
