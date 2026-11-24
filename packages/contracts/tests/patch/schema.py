import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.limits import (
    EVIDENCE_URLS_MAX_COUNT,
    FILE_CONTENT_MAX_LENGTH,
    FILE_PATH_MAX_LENGTH,
    FILES_MAX_COUNT,
    SUMMARY_MAX_LENGTH,
)
from antibody.contracts.patch.schema import Patch, PatchFile


def build_patch_file_payload(action: str, content: str | None) -> dict[str, JsonValue]:
    return {"path": "AGENTS.md", "action": action, "content": content, "reason": "Why"}


def test_create_without_content_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PatchFile.model_validate(build_patch_file_payload("create", None))


def test_replace_without_content_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PatchFile.model_validate(build_patch_file_payload("replace", None))


def test_delete_with_content_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PatchFile.model_validate(build_patch_file_payload("delete", "text"))


def test_delete_without_content_is_accepted() -> None:
    patch_file = PatchFile.model_validate(build_patch_file_payload("delete", None))

    assert patch_file.content is None


def test_unknown_field_is_rejected() -> None:
    payload = build_patch_file_payload("create", "text") | {"mode": "0644"}

    with pytest.raises(ValidationError):
        PatchFile.model_validate(payload)


def build_patch_payload(**overrides: JsonValue) -> dict[str, JsonValue]:
    file_payload: JsonValue = build_patch_file_payload("create", "text")
    payload: dict[str, JsonValue] = {
        "mode": "improvement",
        "group_fingerprint": "abc",
        "rung": "lint_rule",
        "risk_tier": "standard",
        "title": "Title",
        "summary": "Summary",
        "reasoning": "Reasoning",
        "files": [file_payload],
        "evidence_urls": ["https://x/1"],
    }

    return payload | overrides


@pytest.mark.parametrize(
    "overrides",
    [
        {"summary": "x" * (SUMMARY_MAX_LENGTH + 1)},
        {"files": [dict(build_patch_file_payload("create", "t"))] * (FILES_MAX_COUNT + 1)},
        {"evidence_urls": ["https://x/1"] * (EVIDENCE_URLS_MAX_COUNT + 1)},
    ],
)
def test_oversized_patch_fields_are_rejected(overrides: dict[str, JsonValue]) -> None:
    with pytest.raises(ValidationError):
        Patch.model_validate(build_patch_payload(**overrides))


UNSAFE_CODES = (0x00, 0x09, 0x0A, 0x0D, 0x1B, 0x7F, 0x85, 0x202E, 0x2066, 0x200B, 0x200D, 0xFEFF)


@pytest.mark.parametrize("code", UNSAFE_CODES)
def test_title_with_an_unsafe_character_is_rejected(code: int) -> None:
    with pytest.raises(ValidationError):
        Patch.model_validate(build_patch_payload(title=f"Title{chr(code)}more"))


@pytest.mark.parametrize("code", UNSAFE_CODES)
def test_path_with_an_unsafe_character_is_rejected(code: int) -> None:
    payload = build_patch_file_payload("create", "text") | {"path": f"AGENTS{chr(code)}.md"}

    with pytest.raises(ValidationError):
        PatchFile.model_validate(payload)


def test_a_plain_title_and_path_are_accepted() -> None:
    assert Patch.model_validate(build_patch_payload(title="Require type hints in api code"))


def test_patch_at_its_limits_is_accepted() -> None:
    files: list[JsonValue] = [build_patch_file_payload("create", "t")] * FILES_MAX_COUNT

    assert Patch.model_validate(build_patch_payload(files=files)).files


@pytest.mark.parametrize(
    "payload",
    [
        build_patch_file_payload("create", "x" * (FILE_CONTENT_MAX_LENGTH + 1)),
        build_patch_file_payload("create", "t") | {"path": ""},
        build_patch_file_payload("create", "t") | {"path": "a" * (FILE_PATH_MAX_LENGTH + 1)},
    ],
)
def test_invalid_patch_file_size_is_rejected(payload: dict[str, JsonValue]) -> None:
    with pytest.raises(ValidationError):
        PatchFile.model_validate(payload)


@pytest.mark.parametrize(
    "overrides",
    [
        {"evidence_urls": [], "audit_check_ids": []},
        {"group_fingerprint": None},
        {"risk_tier": "never"},
        {"risk_tier": "report_only"},
    ],
)
def test_patch_that_cannot_ship_is_rejected(overrides: dict[str, JsonValue]) -> None:
    with pytest.raises(ValidationError):
        Patch.model_validate(build_patch_payload(**overrides))


def test_vaccine_patch_can_cite_audit_checks_without_a_group() -> None:
    payload = build_patch_payload(
        mode="initial_vaccine",
        group_fingerprint=None,
        evidence_urls=[],
        audit_check_ids=["lint_configured"],
    )

    patch = Patch.model_validate(payload)

    assert patch.audit_check_ids == ("lint_configured",)


def test_patch_failure_cause_defaults_to_undetermined() -> None:
    assert Patch.model_validate(build_patch_payload()).failure_cause is FailureCause.UNDETERMINED


def test_patch_keeps_the_failure_cause_it_is_given() -> None:
    patch = Patch.model_validate(build_patch_payload(failure_cause="needs_enforcement"))

    assert patch.failure_cause is FailureCause.NEEDS_ENFORCEMENT


def test_unknown_failure_cause_on_a_patch_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Patch.model_validate(build_patch_payload(failure_cause="bad_luck"))
