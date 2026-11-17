"""Write the JSON Schema files of every exported model."""

import json
from pathlib import Path

from pydantic import JsonValue

from antibody.contracts.export.build import build_schema
from antibody.contracts.export.registry import EXPORTED_MODELS

INDENT_IN_SPACES = 2


def write_schemas(directory: Path) -> None:
    """Write one `<name>.json` file per exported model.

    Args:
        directory: Existing directory that receives the files.
    """
    for name, model in EXPORTED_MODELS.items():
        write_schema_file(directory / f"{name}.json", build_schema(model))


def write_schema_file(path: Path, schema: dict[str, JsonValue]) -> None:
    """Write one schema as stable, indented JSON.

    Args:
        path: Destination file.
        schema: The schema to write.
    """
    text = json.dumps(schema, indent=INDENT_IN_SPACES, ensure_ascii=False)
    path.write_text(f"{text}\n", encoding="utf-8")
