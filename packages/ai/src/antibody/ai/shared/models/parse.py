from antibody.ai.shared.models.exceptions import InvalidModelNameError
from antibody.ai.shared.models.providers import MODEL_NAME_SEPARATOR
from antibody.ai.shared.models.schema import ModelName


def parse_model_name(model_name: str) -> ModelName:
    """Split a Pydantic AI model name into its provider prefix and the model identifier.

    Args:
        model_name: A name such as openrouter:anthropic/claude-haiku-5.5.

    Returns:
        The prefix before the first colon and the identifier after it.

    Raises:
        InvalidModelNameError: When the prefix or the identifier is empty or missing.
    """
    prefix, separator, identifier = model_name.strip().partition(MODEL_NAME_SEPARATOR)

    if not separator or not prefix or not identifier.strip():
        raise InvalidModelNameError(model_name)

    return ModelName(prefix=prefix, identifier=identifier.strip())
