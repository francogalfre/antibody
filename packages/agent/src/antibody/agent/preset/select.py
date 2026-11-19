from pydantic_ai.settings import ModelSettings

from antibody.agent.preset.load import load_preset_file
from antibody.agent.preset.price import look_up_model_prices
from antibody.agent.preset.providers import ENGINEER_MODEL_SETTINGS, PROVIDER_PREFIXES
from antibody.agent.preset.schema import ModelAssignment, RoleAssignments
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def build_model_assignment(
    model_provider: ModelProvider, model_id: str, model_settings: ModelSettings | None
) -> ModelAssignment:
    """Turn a vendor/model id into a Pydantic AI model name with its prices.

    Args:
        model_provider: The gateway that serves the model.
        model_id: Model id in vendor/model form.
        model_settings: Settings the role needs, such as high reasoning.

    Returns:
        The assignment, with the model written as provider:vendor/model.
    """
    prefix = PROVIDER_PREFIXES[model_provider]

    return ModelAssignment(
        model=f"{prefix}:{model_id}",
        prices=look_up_model_prices(model_id),
        model_settings=model_settings,
    )


def select_role_assignments(
    model_provider: ModelProvider, model_preset: ModelPreset
) -> RoleAssignments:
    """Resolve the configured provider and preset into one model per role.

    Args:
        model_provider: OpenRouter or Vercel AI Gateway.
        model_preset: The economy, balanced or max preset.

    Returns:
        The model and prices of the reader, engineer, critic and judge.
    """
    role_models = load_preset_file().providers[model_provider][model_preset]

    return RoleAssignments(
        reader=build_model_assignment(model_provider, role_models.reader, None),
        engineer=build_model_assignment(
            model_provider, role_models.engineer, ENGINEER_MODEL_SETTINGS
        ),
        critic=build_model_assignment(model_provider, role_models.critic, None),
        judge=build_model_assignment(model_provider, role_models.judge, None),
    )
