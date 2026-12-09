from pathlib import Path

from antibody.action.environment.load import load_step_environment
from antibody.action.steps.agent.services import build_agent_services
from antibody.action.steps.schema import StepContext
from antibody.action.testing.builders import NOW, REPOSITORY
from antibody.action.testing.transport import FakeHttpTransport
from antibody.ai.engineer.research.context7 import Context7Client
from antibody.ai.engineer.research.registry import HttpRegistryClient
from antibody.ai.memory.storage.local import LocalTextFileSystem
from antibody.contracts.configuration.schema import AntibodyConfiguration


def build_context(variables: dict[str, str], process_environment: dict[str, str]) -> StepContext:
    return StepContext(
        environment=load_step_environment({"GITHUB_REPOSITORY": REPOSITORY, **variables}),
        process_environment=process_environment,
        checkout_directory=Path(),
        now=NOW,
        file_system=LocalTextFileSystem(),
    )


def test_the_services_carry_the_research_clients_and_the_economy_models() -> None:
    context = build_context(
        {"ANTIBODY_MODEL_KEY": "model-key", "ANTIBODY_CONTEXT7_KEY": "docs-key"}, {}
    )

    services = build_agent_services(context, AntibodyConfiguration(), FakeHttpTransport())

    assert isinstance(services.documentation_client, Context7Client)
    assert services.documentation_client.headers == {"Authorization": "Bearer docs-key"}
    assert isinstance(services.registry_client, HttpRegistryClient)
    assert services.roles.engineer.model == "openrouter:moonshotai/kimi-k2.7-code"
    assert services.roles.light_engineer is not None
    assert services.roles.light_engineer.model == "openrouter:deepseek/deepseek-v4.1-flash"


def test_the_light_engineer_model_comes_from_the_environment_and_the_key_is_optional() -> None:
    process_environment = {"ANTIBODY_LIGHT_ENGINEER_MODEL": "openrouter:anthropic/claude-haiku-5.5"}
    context = build_context({"ANTIBODY_MODEL_KEY": "model-key"}, process_environment)

    services = build_agent_services(context, AntibodyConfiguration(), FakeHttpTransport())

    assert isinstance(services.documentation_client, Context7Client)
    assert services.documentation_client.headers == {}
    assert services.roles.light_engineer is not None
    assert services.roles.light_engineer.model == "openrouter:anthropic/claude-haiku-5.5"
