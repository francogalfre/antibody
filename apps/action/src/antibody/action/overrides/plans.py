from pydantic import ValidationError

from antibody.action.overrides.exceptions import ModelPlanError
from antibody.action.overrides.messages import (
    INVALID_PLANS_MESSAGE,
    SAME_FAMILY_PLAN_MESSAGE,
    UNKNOWN_PLAN_MESSAGE,
    UNPRICED_PLAN_MODEL_MESSAGE,
)
from antibody.ai.shared.models.exceptions import UnknownModelPriceError
from antibody.ai.shared.models.family import is_same_model_family
from antibody.ai.shared.models.plans import DEFAULT_MODEL_PLANS, MODEL_PLANS_ADAPTER
from antibody.ai.shared.models.price import look_up_model_prices
from antibody.ai.shared.models.select import to_gateway_model_id
from antibody.contracts.configuration.enums import ModelProvider
from antibody.contracts.configuration.schema import ModelPlan


def describe_first_error(error: ValidationError) -> str:
    """Name the first field that is wrong and why.

    Args:
        error: The validation error of the plans JSON.

    Returns:
        The location of the first error, such as economy.reader, and its message.
    """
    first_error = error.errors()[0]
    location = ".".join(str(part) for part in first_error["loc"]) or "the JSON"

    return f"{location}: {first_error['msg']}"


def parse_model_plans(plans_text: str) -> dict[str, ModelPlan]:
    """Parse the plans JSON object and validate every plan with the contract model.

    Args:
        plans_text: The value of ANTIBODY_MODEL_PLANS, a JSON object keyed by plan name.

    Returns:
        The plans keyed by name.

    Raises:
        ModelPlanError: When the JSON is not valid or a plan misses a role or has a bad id.
    """
    try:
        return MODEL_PLANS_ADAPTER.validate_json(plans_text)

    except ValidationError as error:
        raise ModelPlanError(
            INVALID_PLANS_MESSAGE.format(details=describe_first_error(error))
        ) from error


def require_priced_models(model_provider: ModelProvider, plan_name: str, plan: ModelPlan) -> None:
    """Require every model of a plan to have a price, because the budget needs one.

    Args:
        model_provider: The gateway that serves the models.
        plan_name: The name of the plan, for the message.
        plan: The plan to check.

    Raises:
        ModelPlanError: When a model of the plan has no price.
    """
    for model_id in (plan.reader, plan.engineer, plan.reviewer):
        try:
            look_up_model_prices(to_gateway_model_id(model_provider, model_id))

        except UnknownModelPriceError as error:
            raise ModelPlanError(
                UNPRICED_PLAN_MODEL_MESSAGE.format(plan_name=plan_name, model_id=model_id)
            ) from error


def require_other_reviewer_family(plan_name: str, plan: ModelPlan) -> None:
    """Require the reviewer to come from another model family than the engineer.

    Args:
        plan_name: The name of the plan, for the message.
        plan: The plan to check.

    Raises:
        ModelPlanError: When the engineer and the reviewer share a family.
    """
    if is_same_model_family(plan.engineer, plan.reviewer):
        raise ModelPlanError(SAME_FAMILY_PLAN_MESSAGE.format(plan_name=plan_name))


def resolve_model_plans(
    model_provider: ModelProvider, plans_text: str | None
) -> dict[str, ModelPlan]:
    """Pick the plans from the environment when they are set, otherwise the built-in plans.

    Args:
        model_provider: The gateway that serves the models of the plans.
        plans_text: The value of ANTIBODY_MODEL_PLANS, or None when not set.

    Returns:
        The plans keyed by name.

    Raises:
        ModelPlanError: When the environment plans are not valid.
    """
    if plans_text is None:
        return DEFAULT_MODEL_PLANS

    plans = parse_model_plans(plans_text)

    for plan_name, plan in plans.items():
        require_priced_models(model_provider, plan_name, plan)
        require_other_reviewer_family(plan_name, plan)

    return plans


def select_model_plan(plans: dict[str, ModelPlan], plan_name: str) -> ModelPlan:
    """Find the plan the run uses.

    Args:
        plans: The plans keyed by name.
        plan_name: The plan named by ANTIBODY_MODEL_PRESET or the repository configuration.

    Returns:
        The plan.

    Raises:
        ModelPlanError: When no plan has that name.
    """
    plan = plans.get(plan_name)

    if plan is None:
        defined_names = ", ".join(sorted(plans))
        raise ModelPlanError(
            UNKNOWN_PLAN_MESSAGE.format(plan_name=plan_name, defined_names=defined_names)
        )

    return plan
