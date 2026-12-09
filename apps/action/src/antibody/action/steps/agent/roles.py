import sys

from antibody.action.oidc.key import resolve_model_key
from antibody.action.oidc.schema import HttpTransport
from antibody.action.overrides.load import build_model_overrides, load_environment_overrides
from antibody.action.overrides.plans import resolve_model_plans, select_model_plan
from antibody.action.steps.agent.key import export_decision_key, export_model_key
from antibody.action.steps.agent.mask import mask_secret
from antibody.action.steps.schema import StepContext
from antibody.ai.shared.models.schema import ModelSelection, RoleAssignments
from antibody.ai.shared.models.select import select_role_assignments
from antibody.contracts.configuration.enums import ModelProvider
from antibody.contracts.configuration.schema import AntibodyConfiguration


def prepare_model_keys(
    context: StepContext, model_provider: ModelProvider, transport: HttpTransport
) -> None:
    """Resolve the model key and the optional decision key, mask them and export them.

    Args:
        context: The step context with the environment and the process environment.
        model_provider: The gateway the model key belongs to.
        transport: Sends the OIDC request when no model key is configured.
    """
    model_key = resolve_model_key(context.environment, transport)
    mask_secret(model_key, sys.stdout, context.process_environment)
    export_model_key(model_provider, model_key, context.process_environment)

    decision_key = context.environment.decision_key.get_secret_value()

    if decision_key:
        mask_secret(decision_key, sys.stdout, context.process_environment)
        export_decision_key(decision_key, context.process_environment)


def prepare_role_assignments(
    context: StepContext, configuration: AntibodyConfiguration, transport: HttpTransport
) -> RoleAssignments:
    """Pick the models, with the environment winning over the preset, and make the keys available.

    Args:
        context: The step context with the environment and the process environment.
        configuration: The repository configuration, which the environment overrides.
        transport: Sends the OIDC request when no model key is configured.

    Returns:
        One model per role, plus the decision model when a decision key is set.
    """
    overrides = load_environment_overrides(context.process_environment)
    model_provider = overrides.model_provider or configuration.model_provider
    plan_name = overrides.model_preset or configuration.model_preset
    plans = resolve_model_plans(model_provider, overrides.model_plans)
    plan = select_model_plan(plans, plan_name)

    prepare_model_keys(context, model_provider, transport)

    decision_key = context.environment.decision_key.get_secret_value()
    model_overrides = build_model_overrides(overrides, decision_key)
    selection = ModelSelection(
        model_provider=model_provider, plan_name=plan_name, plan=plan, overrides=model_overrides
    )

    return select_role_assignments(selection)
