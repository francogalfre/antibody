"""Build the self-contained JSON Schema of one contract model."""

from pydantic import JsonValue

from antibody.contracts.base.model import ContractModel
from antibody.contracts.export.inline import inline_references


def build_schema(model: type[ContractModel]) -> dict[str, JsonValue]:
    """Build the inlined JSON Schema of a model.

    Args:
        model: The contract model to describe.

    Returns:
        A JSON Schema with no references.
    """
    return inline_references(model.model_json_schema())
