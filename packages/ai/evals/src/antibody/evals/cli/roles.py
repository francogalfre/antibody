import os

from antibody.action.environment.load import load_step_environment
from antibody.action.overrides.load import build_model_overrides, load_environment_overrides
from antibody.action.steps.agent.key import export_decision_key
from antibody.ai.shared.models.schema import RoleAssignments
from antibody.ai.shared.models.select import select_role_assignments
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def select_roles_from_environment(
    model_provider: ModelProvider, model_preset: ModelPreset
) -> RoleAssignments:
    """Pick the role models, with the model variables of the process environment on top.

    Args:
        model_provider: The gateway chosen on the command line.
        model_preset: The preset chosen on the command line.

    Returns:
        One model per role, plus the decision model when ANTIBODY_DECISION_KEY is set.
    """
    decision_key = load_step_environment(os.environ).decision_key.get_secret_value()
    overrides = build_model_overrides(load_environment_overrides(os.environ), decision_key)

    if decision_key:
        export_decision_key(decision_key, os.environ)

    return select_role_assignments(model_provider, model_preset, overrides)
