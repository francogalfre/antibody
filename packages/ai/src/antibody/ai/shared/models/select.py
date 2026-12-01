from pydantic_ai.settings import ModelSettings

from antibody.ai.shared.models.exceptions import ModelProviderMismatchError
from antibody.ai.shared.models.load import load_preset_file
from antibody.ai.shared.models.parse import parse_model_name
from antibody.ai.shared.models.price import look_up_model_prices
from antibody.ai.shared.models.providers import (
    ENGINEER_MODEL_SETTINGS,
    ENGINEER_OUTPUT_TOKENS_LIMIT,
    MODEL_NAME_SEPARATOR,
    PROVIDER_PREFIXES,
    REVIEWER_MODEL_SETTINGS,
)
from antibody.ai.shared.models.schema import (
    ModelAssignment,
    ModelOverrides,
    RoleAssignments,
    RoleModels,
)
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def build_model_assignment(
    model_name: str, model_settings: ModelSettings | None, max_output_tokens: int | None = None
) -> ModelAssignment:
    """Pair a Pydantic AI model name with its prices.

    Args:
        model_name: Name in provider:identifier form.
        model_settings: Settings the role needs, such as high reasoning.
        max_output_tokens: Cap on the output tokens of one request, or None for the role default.

    Returns:
        The assignment.

    Raises:
        InvalidModelNameError: When the name has no prefix or no identifier.
        UnknownModelPriceError: When the model has no price.
    """
    identifier = parse_model_name(model_name).identifier

    return ModelAssignment(
        model=model_name,
        prices=look_up_model_prices(identifier),
        model_settings=model_settings,
        max_output_tokens=max_output_tokens,
    )


def resolve_role_model_name(
    model_provider: ModelProvider, preset_model_id: str, override: str | None
) -> str:
    """Pick the override when one is set, otherwise the preset model of the provider.

    Args:
        model_provider: The gateway that serves the role models.
        preset_model_id: Model id in vendor/model form from the presets file.
        override: A full model name from the environment, or None.

    Returns:
        The model name to run.

    Raises:
        InvalidModelNameError: When the override is not a valid name.
        ModelProviderMismatchError: When the override names another gateway.
    """
    prefix = PROVIDER_PREFIXES[model_provider]

    if override is None:
        return f"{prefix}{MODEL_NAME_SEPARATOR}{preset_model_id}"

    if parse_model_name(override).prefix != prefix:
        raise ModelProviderMismatchError(override)

    return override


def resolve_role_model_names(
    model_provider: ModelProvider, role_models: RoleModels, overrides: ModelOverrides
) -> RoleModels:
    """Turn the preset ids of every role into full model names, overrides first.

    Args:
        model_provider: The gateway that serves the role models.
        role_models: The preset model ids of the roles.
        overrides: Model names that win over the preset.

    Returns:
        The full model name of every role. The judge always follows the preset.
    """
    return RoleModels(
        reader=resolve_role_model_name(model_provider, role_models.reader, overrides.reader),
        engineer=resolve_role_model_name(model_provider, role_models.engineer, overrides.engineer),
        reviewer=resolve_role_model_name(model_provider, role_models.reviewer, overrides.reviewer),
        judge=resolve_role_model_name(model_provider, role_models.judge, None),
        light_engineer=resolve_role_model_name(
            model_provider, role_models.light_engineer, overrides.light_engineer
        ),
    )


def build_decision_assignment(decision_model: str | None) -> ModelAssignment | None:
    """Build the decision model assignment when a decision model is named.

    Args:
        decision_model: A full model name such as typesafe:jev-latest, or None.

    Returns:
        The assignment, or None when decisions are off.
    """
    if decision_model is None:
        return None

    return build_model_assignment(decision_model, None)


def select_role_assignments(
    model_provider: ModelProvider, model_preset: ModelPreset, overrides: ModelOverrides
) -> RoleAssignments:
    """Resolve the provider, the preset and the overrides into one model per role.

    Args:
        model_provider: OpenRouter or Vercel AI Gateway.
        model_preset: The economy, balanced or max preset.
        overrides: Model names that win over the preset, and the decision model when enabled.

    Returns:
        The model and prices of the reader, engineer, light engineer, reviewer and judge, plus
        the decision model when one is named.
    """
    preset_models = load_preset_file().providers[model_provider][model_preset]
    names = resolve_role_model_names(model_provider, preset_models, overrides)

    return RoleAssignments(
        reader=build_model_assignment(names.reader, None),
        engineer=build_model_assignment(
            names.engineer,
            ENGINEER_MODEL_SETTINGS[model_preset],
            ENGINEER_OUTPUT_TOKENS_LIMIT[model_preset],
        ),
        reviewer=build_model_assignment(names.reviewer, REVIEWER_MODEL_SETTINGS),
        judge=build_model_assignment(names.judge, None),
        decision=build_decision_assignment(overrides.decision),
        light_engineer=build_model_assignment(names.light_engineer, None),
    )
