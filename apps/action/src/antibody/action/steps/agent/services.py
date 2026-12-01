import sys

from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.mask import mask_secret
from antibody.action.steps.agent.roles import prepare_role_assignments
from antibody.action.steps.agent.schema import AgentServices
from antibody.action.steps.schema import StepContext
from antibody.ai.engineer.research.context7 import Context7Client
from antibody.ai.engineer.research.registry import HttpRegistryClient
from antibody.contracts.configuration.schema import AntibodyConfiguration


def build_agent_services(
    context: StepContext, configuration: AntibodyConfiguration, transport: HttpTransport
) -> AgentServices:
    """Build the models and the research clients of the agent job.

    Args:
        context: The step context with the environment and the process environment.
        configuration: The repository configuration.
        transport: Sends the OIDC request when no model key is configured.

    Returns:
        One model per role, the documentation client with the optional Context7 key and the
        registry client. Only the agent job calls this, so no other job holds a key.
    """
    roles = prepare_role_assignments(context, configuration, transport)
    context7_key = context.environment.context7_key.get_secret_value()

    if context7_key:
        mask_secret(context7_key, sys.stdout, context.process_environment)

    return AgentServices(
        roles=roles,
        documentation_client=Context7Client(context7_key or None),
        registry_client=HttpRegistryClient(),
    )
