import sys

from antibody.action.oidc.key import resolve_model_key
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.key import export_model_key
from antibody.action.steps.agent.mask import mask_secret
from antibody.action.steps.schema import StepContext
from antibody.agent.preset.schema import RoleAssignments
from antibody.agent.preset.select import select_role_assignments
from antibody.contracts.configuration.schema import AntibodyConfiguration


def prepare_role_assignments(
    context: StepContext, configuration: AntibodyConfiguration, transport: HttpTransport
) -> RoleAssignments:
    """Resolve the model key, mask it, make it available to Pydantic AI, and pick the models."""
    key = resolve_model_key(context.environment, transport)
    mask_secret(key, sys.stdout)
    export_model_key(configuration.model_provider, key, context.process_environment)

    return select_role_assignments(configuration.model_provider, configuration.model_preset)
