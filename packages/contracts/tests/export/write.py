"""Tests for writing the JSON Schema files."""

from pathlib import Path

from antibody.contracts.export.registry import EXPORTED_MODELS
from antibody.contracts.export.write import write_schemas


def test_one_file_is_written_per_model(tmp_path: Path) -> None:
    write_schemas(tmp_path)

    written_names = {path.stem for path in tmp_path.glob("*.json")}

    assert written_names == set(EXPORTED_MODELS)


def test_written_schemas_are_self_contained(tmp_path: Path) -> None:
    write_schemas(tmp_path)

    for path in tmp_path.glob("*.json"):
        text = path.read_text(encoding="utf-8")
        assert "$ref" not in text
        assert "$defs" not in text
