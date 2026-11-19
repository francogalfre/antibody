from antibody.agent.errors.exceptions import UnsupportedProviderError
from antibody.agent.preset.models import PRESET_MODELS
from antibody.agent.preset.schema import ModelAssignment
from antibody.contracts.configuration.enums import ModelPreset


def select_model_assignment(model_provider: str, model_preset: ModelPreset) -> ModelAssignment:
    """Turn the configured provider and preset into a model and its prices.

    Args:
        model_provider: Provider name from the configuration, such as anthropic.
        model_preset: The economy, balanced or max preset.

    Returns:
        The model name in provider:model form with its prices.

    Raises:
        UnsupportedProviderError: When the provider has no preset table.
    """
    presets = PRESET_MODELS.get(model_provider)

    if presets is None:
        raise UnsupportedProviderError(model_provider)

    choice = presets[model_preset]

    return ModelAssignment(model=f"{model_provider}:{choice.name}", prices=choice.prices)
