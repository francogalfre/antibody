import pytest
from openai import AsyncOpenAI
from pydantic_ai.models import ModelRequestParameters, infer_model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers import Provider
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai.providers.vercel import VercelProvider

from antibody.ai.shared.models.exceptions import (
    UnknownModelPriceError,
)
from antibody.ai.shared.models.family import extract_model_family
from antibody.ai.shared.models.load import load_preset_file
from antibody.ai.shared.models.price import look_up_model_prices
from antibody.ai.shared.models.schema import ModelOverrides
from antibody.ai.shared.models.select import select_role_assignments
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
    assert "moonshotai/kimi-k2.7-code" in repr(model)


def test_vercel_names_resolve_to_a_chat_model() -> None:
    roles = select_role_assignments(
        ModelProvider.VERCEL_AI_GATEWAY, ModelPreset.BALANCED, ModelOverrides()
    )

    assert isinstance(roles.reviewer.model, str)
    model = infer_model(roles.reviewer.model, provider_factory=build_test_provider)

    assert isinstance(model, OpenAIChatModel)
    assert "zai/glm-5.3" in repr(model)


def test_economy_engineer_thinks_low_and_is_capped_and_the_other_roles_use_defaults() -> None:
    roles = select_role_assignments(ModelProvider.OPENROUTER, ModelPreset.ECONOMY, ModelOverrides())

    assert roles.engineer.model_settings == {"thinking": "low"}
    assert roles.engineer.max_output_tokens == 4_000
    assert roles.reader.model_settings is None


def test_max_engineer_keeps_thinking_high() -> None:
    roles = select_role_assignments(ModelProvider.OPENROUTER, ModelPreset.MAX, ModelOverrides())

    assert roles.engineer.model_settings == {"thinking": "high"}


def test_the_reviewer_reasoning_is_off_and_openrouter_sends_effort_none() -> None:
    roles = select_role_assignments(ModelProvider.OPENROUTER, ModelPreset.ECONOMY, ModelOverrides())

    assert isinstance(roles.reviewer.model, str)
    model = infer_model(roles.reviewer.model, provider_factory=build_test_provider)
    settings, _ = model.prepare_request(roles.reviewer.model_settings, ModelRequestParameters())

    assert roles.reviewer.model_settings == {"thinking": False}
    assert settings is not None
    assert settings.get("extra_body") == {"reasoning": {"effort": "none"}}


def test_economy_reviewer_is_deepseek_on_both_gateways() -> None:
    for model_provider in ModelProvider:
        roles = select_role_assignments(model_provider, ModelPreset.ECONOMY, ModelOverrides())

        assert isinstance(roles.reviewer.model, str)
        assert roles.reviewer.model.endswith(":deepseek/deepseek-v4.1-flash")


def test_every_preset_model_has_a_price() -> None:
    preset_file = load_preset_file()

    for table in preset_file.providers.values():
        for role_models in table.values():
            for model_id in role_models.model_dump().values():
                assert look_up_model_prices(model_id).input_dollars_per_million_tokens > 0


def test_reviewer_is_a_different_family_from_the_engineer_in_every_preset() -> None:
    preset_file = load_preset_file()

    for table in preset_file.providers.values():
        for role_models in table.values():
            engineer_family = extract_model_family(role_models.engineer)
            assert extract_model_family(role_models.reviewer) != engineer_family


def test_a_model_without_a_price_is_rejected() -> None:
    with pytest.raises(UnknownModelPriceError):
        look_up_model_prices("anthropic/unknown")


def test_every_preset_has_a_light_engineer_with_a_price() -> None:
    for model_provider in ModelProvider:
        for model_preset in ModelPreset:
            roles = select_role_assignments(model_provider, model_preset, ModelOverrides())

            assert roles.light_engineer is not None


def test_economy_is_cheap_and_names_the_expected_models() -> None:
    roles = select_role_assignments(ModelProvider.OPENROUTER, ModelPreset.ECONOMY, ModelOverrides())

    assert roles.engineer.model == "openrouter:z-ai/glm-5.3"
    assert roles.light_engineer is not None
    assert roles.light_engineer.model == "openrouter:deepseek/deepseek-v4.1-flash"
    assert roles.reader.prices.cached_input_dollars_per_million_tokens == 0.001


def test_model_families_group_vendors_that_share_a_model_line() -> None:
    assert extract_model_family("z-ai/glm-5.3") == "glm"
    assert extract_model_family("moonshotai/kimi-k2.7-code") == "kimi"
    assert extract_model_family("x-ai/grok-4.3") == "grok"
    assert extract_model_family("spacexai/grok-4.3") == "grok"
    assert extract_model_family("zai/glm-5.3") == "glm"
    assert extract_model_family("alibaba/qwen3.8-flash") == "qwen"
    assert extract_model_family("deepseek/deepseek-v4-pro") == "deepseek"
    assert extract_model_family("qwen/qwen3.8-flash") == "qwen"
    assert extract_model_family("minimax/minimax-m2") == "minimax"


def test_vercel_presets_use_the_gateway_vendor_ids() -> None:
    roles = select_role_assignments(
        ModelProvider.VERCEL_AI_GATEWAY, ModelPreset.MAX, ModelOverrides()
    )

    assert roles.reviewer.model == "vercel:spacexai/grok-4.3"
    assert roles.reader.model == "vercel:alibaba/qwen3.8-flash"
