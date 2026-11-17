import pytest

from antibody.agent.errors.exceptions import UnsupportedProviderError
from antibody.agent.preset.models import PRESET_MODELS
from antibody.agent.preset.select import select_model_assignment
from antibody.contracts.configuration.enums import ModelPreset


@pytest.mark.parametrize(
    ("preset", "expected_model"),
    [
        (ModelPreset.ECONOMY, "anthropic:claude-haiku-5-5"),
        (ModelPreset.BALANCED, "anthropic:claude-sonnet-5-5"),
        (ModelPreset.MAX, "anthropic:claude-opus-5-5"),
    ],
)
def test_anthropic_presets_resolve_to_the_expected_models(
    preset: ModelPreset, expected_model: str
) -> None:
    assert select_model_assignment("anthropic", preset).model == expected_model


def test_every_provider_defines_every_preset() -> None:
    for presets in PRESET_MODELS.values():
        assert set(presets) == set(ModelPreset)


def test_unknown_provider_is_rejected() -> None:
    with pytest.raises(UnsupportedProviderError):
        select_model_assignment("nowhere", ModelPreset.BALANCED)
