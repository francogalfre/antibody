import os

from antibody.action.environment.load import load_step_environment
from antibody.action.overrides.load import build_model_overrides, load_environment_overrides
from antibody.action.overrides.plans import resolve_model_plans, select_model_plan
from antibody.action.steps.agent.key import export_decision_key
from antibody.ai.shared.models.schema import ModelSelection, RoleAssignments
from antibody.ai.shared.models.select import select_role_assignments
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def select_roles_from_environment(
    model_provider: ModelProvider, model_preset: ModelPreset
) -> RoleAssignments:
    """Pick the role models of a plan, with the model variables of the process environment on top.

    Args:
        model_provider: The gateway chosen on the command line.
        model_preset: The plan chosen on the command line.

    Returns:
        One model per role, plus the decision model when ANTIBODY_DECISION_KEY is set.
    """
    decision_key = load_step_environment(os.environ).decision_key.get_secret_value()
    environment_overrides = load_environment_overrides(os.environ)
    plans = resolve_model_plans(model_provider, environment_overrides.model_plans)
    selection = ModelSelection(
        model_provider=model_provider,
        plan_name=model_preset,
        plan=select_model_plan(plans, model_preset),
        overrides=build_model_overrides(environment_overrides, decision_key),
    )

    if decision_key:
        export_decision_key(decision_key, os.environ)

    return select_role_assignments(selection)
