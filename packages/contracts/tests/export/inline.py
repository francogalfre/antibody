"""Tests for reference inlining."""

from typing import TYPE_CHECKING

from antibody.contracts.export.inline import inline_references

if TYPE_CHECKING:
    from pydantic import JsonValue


def test_reference_is_replaced_by_its_definition() -> None:
    schema: dict[str, JsonValue] = {
        "$defs": {"Name": {"type": "string"}},
        "properties": {"first": {"$ref": "#/$defs/Name", "description": "First name"}},
    }

    inlined = inline_references(schema)

    assert inlined == {
        "properties": {"first": {"type": "string", "description": "First name"}},
    }


def test_nested_references_are_replaced() -> None:
    schema: dict[str, JsonValue] = {
        "$defs": {
            "Outer": {"properties": {"inner": {"$ref": "#/$defs/Inner"}}},
            "Inner": {"type": "integer"},
        },
        "items": [{"$ref": "#/$defs/Outer"}],
    }

    inlined = inline_references(schema)

    assert inlined == {"items": [{"properties": {"inner": {"type": "integer"}}}]}
