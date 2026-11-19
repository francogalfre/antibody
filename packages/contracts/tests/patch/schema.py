import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.patch.limits import (
    EVIDENCE_URLS_MAX_COUNT,
    FILE_CONTENT_MAX_LENGTH,
    FILE_PATH_MAX_LENGTH,
    FILES_MAX_COUNT,
    SUMMARY_MAX_LENGTH,
)
from antibody.contracts.patch.schema import Patch, PatchFile


def build_patch_file_payload(action: str, content: str | None) -> dict[str, JsonValue]:
    return {"path": "AGENTS.md", "action": action, "content": content}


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
        "group_fingerprint": "abc",
        "fix_kind": "edit_rule",
        "title": "Title",
        "summary": "Summary",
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
