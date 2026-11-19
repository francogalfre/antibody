from pydantic import ValidationError

from antibody.harness.manifest.jsonc import strip_jsonc
from antibody.harness.manifest.schema import TypescriptConfiguration


def parse_typescript_configuration(text: str) -> TypescriptConfiguration:
    """Parse the text of a tsconfig.json or jsconfig.json file.

    Args:
        text: Content of the file, comments and trailing commas allowed.

    Returns:
        The configuration, or a non-strict empty one when the content is not valid.
    """
    try:
        return TypescriptConfiguration.model_validate_json(strip_jsonc(text))

    except ValidationError:
        return TypescriptConfiguration()
