"""Tests for the patch models."""

import pytest
from pydantic import JsonValue, ValidationError

from antibody.contracts.patch.schema import PatchFile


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
