from pydantic_ai.settings import ModelSettings

from antibody.ai.shared.models.exceptions import ModelProviderMismatchError
from antibody.ai.shared.models.parse import parse_model_name
from antibody.ai.shared.models.price import look_up_model_prices
from antibody.ai.shared.models.providers import (
    DEFAULT_ENGINEER_MODEL_SETTINGS,
    DEFAULT_ENGINEER_OUTPUT_TOKENS_LIMIT,
    ENGINEER_MODEL_SETTINGS_BY_PLAN,
    ENGINEER_OUTPUT_TOKENS_LIMIT_BY_PLAN,
    GATEWAY_VENDOR_NAMES,
    MODEL_ID_SEPARATOR,
    MODEL_NAME_SEPARATOR,
    PROVIDER_PREFIXES,
    REVIEWER_MODEL_SETTINGS,
)
from antibody.ai.shared.models.schema import (
    ModelAssignment,
    ModelSelection,
    RoleAssignments,
)
from antibody.contracts.configuration.enums import ModelProvider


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


def to_gateway_model_id(model_provider: ModelProvider, plan_model_id: str) -> str:
    """Rename the vendor of a plan model id to the vendor prefix the gateway uses.

    Args:
        model_provider: The gateway that serves the model.
        plan_model_id: Model id in vendor/model form, as the plans write it.

    Returns:
        The same id with the gateway's vendor prefix, or the id unchanged.
    """
    vendor, separator, model = plan_model_id.partition(MODEL_ID_SEPARATOR)
    gateway_vendor = GATEWAY_VENDOR_NAMES[model_provider].get(vendor, vendor)

    return f"{gateway_vendor}{separator}{model}"


def resolve_role_model_name(
    model_provider: ModelProvider, plan_model_id: str, override: str | None
) -> str:
    """Pick the override when one is set, otherwise the plan model of the provider.

    Args:
        model_provider: The gateway that serves the role models.
        plan_model_id: Model id in vendor/model form from the plan.
        override: A full model name from the environment, or None.

    Returns:
        The model name to run.

    Raises:
        InvalidModelNameError: When the override is not a valid name.
        ModelProviderMismatchError: When the override names another gateway.
    """
    prefix = PROVIDER_PREFIXES[model_provider]

    if override is None:
        return f"{prefix}{MODEL_NAME_SEPARATOR}{to_gateway_model_id(model_provider, plan_model_id)}"

    if parse_model_name(override).prefix != prefix:
        raise ModelProviderMismatchError(override)

    return override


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


def select_role_assignments(selection: ModelSelection) -> RoleAssignments:
    """Resolve the provider, the plan and the overrides into one model per role.

    The cheap reader model also runs the judge and the light engineer. Only the engineer and
    the reviewer come from the plan's own choice.

    Args:
        selection: The gateway, the plan name and plan, and the overrides that win over it.

    Returns:
        The model and prices of every role, plus the decision model when one is named.
    """
    provider = selection.model_provider
    plan = selection.plan
    overrides = selection.overrides
    reader_name = resolve_role_model_name(provider, plan.reader, overrides.reader)
    engineer_name = resolve_role_model_name(provider, plan.engineer, overrides.engineer)
    reviewer_name = resolve_role_model_name(provider, plan.reviewer, overrides.reviewer)
    light_engineer_name = resolve_role_model_name(provider, plan.reader, overrides.light_engineer)
    judge_name = resolve_role_model_name(provider, plan.reader, None)

    return RoleAssignments(
        reader=build_model_assignment(reader_name, None),
        engineer=build_model_assignment(
            engineer_name,
            ENGINEER_MODEL_SETTINGS_BY_PLAN.get(
                selection.plan_name, DEFAULT_ENGINEER_MODEL_SETTINGS
            ),
            ENGINEER_OUTPUT_TOKENS_LIMIT_BY_PLAN.get(
                selection.plan_name, DEFAULT_ENGINEER_OUTPUT_TOKENS_LIMIT
            ),
        ),
        reviewer=build_model_assignment(reviewer_name, REVIEWER_MODEL_SETTINGS),
        judge=build_model_assignment(judge_name, None),
        decision=build_decision_assignment(overrides.decision),
        light_engineer=build_model_assignment(light_engineer_name, None),
    )
