from pydantic_ai.models import known_model_names

from antibody.agent.preset.models import PRESET_MODELS


def test_every_preset_model_is_a_known_pydantic_ai_model() -> None:
    known_names = set(known_model_names())

    for provider, presets in PRESET_MODELS.items():
        for choice in presets.values():
            assert f"{provider}:{choice.name}" in known_names
