import pytest
from openai import AsyncOpenAI
from pydantic_ai.models import infer_model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers import Provider
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai.providers.vercel import VercelProvider

from antibody.ai.models.exceptions import (
    UnknownModelPriceError,
)
from antibody.ai.models.family import extract_model_family
from antibody.ai.models.load import load_preset_file
from antibody.ai.models.price import look_up_model_prices
from antibody.ai.models.schema import ModelOverrides
from antibody.ai.models.select import select_role_assignments
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def build_test_provider(provider_name: str) -> Provider[AsyncOpenAI]:
    if provider_name == "openrouter":
        return OpenRouterProvider(api_key="test-key")

    return VercelProvider(api_key="test-key")


@pytest.mark.parametrize("model_provider", list(ModelProvider))
@pytest.mark.parametrize("model_preset", list(ModelPreset))
def test_every_role_resolves_to_a_model_with_a_price(
    model_provider: ModelProvider, model_preset: ModelPreset
) -> None:
    roles = select_role_assignments(model_provider, model_preset, ModelOverrides())

    for assignment in (roles.reader, roles.engineer, roles.reviewer, roles.judge):
        assert isinstance(assignment.model, str)
        assert assignment.prices.output_dollars_per_million_tokens > 0


def test_openrouter_names_resolve_to_the_openrouter_model() -> None:
    roles = select_role_assignments(
        ModelProvider.OPENROUTER, ModelPreset.BALANCED, ModelOverrides()
    )

    assert isinstance(roles.engineer.model, str)
    model = infer_model(roles.engineer.model, provider_factory=build_test_provider)

    assert isinstance(model, OpenRouterModel)
    assert "anthropic/claude-opus-5.5" in repr(model)


def test_vercel_names_resolve_to_a_chat_model() -> None:
    roles = select_role_assignments(
        ModelProvider.VERCEL_AI_GATEWAY, ModelPreset.BALANCED, ModelOverrides()
    )

    assert isinstance(roles.reviewer.model, str)
    model = infer_model(roles.reviewer.model, provider_factory=build_test_provider)

    assert isinstance(model, OpenAIChatModel)
    assert "openai/gpt-6-sol" in repr(model)


def test_engineer_thinks_hard_and_the_other_roles_use_defaults() -> None:
    roles = select_role_assignments(ModelProvider.OPENROUTER, ModelPreset.ECONOMY, ModelOverrides())

    assert roles.engineer.model_settings == {"thinking": "high"}
    assert roles.reader.model_settings is None


def test_every_preset_model_has_a_price() -> None:
    preset_file = load_preset_file()

    for table in preset_file.providers.values():
        for role_models in table.values():
            for model_id in role_models.model_dump().values():
                assert look_up_model_prices(model_id).input_dollars_per_million_tokens > 0


def test_critic_is_a_different_family_from_the_engineer_in_every_preset() -> None:
    preset_file = load_preset_file()

    for table in preset_file.providers.values():
        for role_models in table.values():
            engineer_family = extract_model_family(role_models.engineer)
            assert extract_model_family(role_models.reviewer) != engineer_family


def test_a_model_without_a_price_is_rejected() -> None:
    with pytest.raises(UnknownModelPriceError):
        look_up_model_prices("anthropic/unknown")
