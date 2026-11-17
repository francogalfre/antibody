"""Replace local references in a JSON Schema with the definitions they point to."""

from pydantic import JsonValue

DEFINITIONS_KEY = "$defs"
REFERENCE_KEY = "$ref"
REFERENCE_PREFIX = "#/$defs/"


def inline_references(schema: dict[str, JsonValue]) -> dict[str, JsonValue]:
    """Return a self-contained schema with no references and no definitions.

    Args:
        schema: A JSON Schema whose references all point into its own definitions.

    Returns:
        The same schema with every reference replaced by its definition.
    """
    definitions = _read_definitions(schema)
    body = {key: child for key, child in schema.items() if key != DEFINITIONS_KEY}
    return _inline_mapping(body, definitions)


def _read_definitions(schema: dict[str, JsonValue]) -> dict[str, JsonValue]:
    definitions = schema.get(DEFINITIONS_KEY, {})
    return definitions if isinstance(definitions, dict) else {}


def _inline_node(node: JsonValue, definitions: dict[str, JsonValue]) -> JsonValue:
    if isinstance(node, dict):
        return _inline_mapping(node, definitions)
    if isinstance(node, list):
        return [_inline_node(child, definitions) for child in node]
    return node


def _inline_mapping(
    mapping: dict[str, JsonValue], definitions: dict[str, JsonValue]
) -> dict[str, JsonValue]:
    reference = mapping.get(REFERENCE_KEY)
    if not isinstance(reference, str):
        return {key: _inline_node(child, definitions) for key, child in mapping.items()}
    target = definitions[reference.removeprefix(REFERENCE_PREFIX)]
    siblings = {key: child for key, child in mapping.items() if key != REFERENCE_KEY}
    expanded = {**target, **siblings} if isinstance(target, dict) else siblings
    return _inline_mapping(expanded, definitions)
