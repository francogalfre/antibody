from antibody.agent.budget.schema import ModelPrices
from antibody.agent.preset.schema import ModelChoice
from antibody.contracts.configuration.enums import ModelPreset

PRESET_MODELS: dict[str, dict[ModelPreset, ModelChoice]] = {
    "anthropic": {
        ModelPreset.ECONOMY: ModelChoice("claude-haiku-5-5", ModelPrices(0.5, 0.5)),
        ModelPreset.BALANCED: ModelChoice("claude-sonnet-5-5", ModelPrices(2.0, 10.0)),
        ModelPreset.MAX: ModelChoice("claude-opus-5-5", ModelPrices(4.0, 20.0)),
    },
    "openai": {
        ModelPreset.ECONOMY: ModelChoice("gpt-5.4-nano", ModelPrices(0.2, 1.25)),
        ModelPreset.BALANCED: ModelChoice("gpt-5.4-mini", ModelPrices(0.75, 4.5)),
        ModelPreset.MAX: ModelChoice("gpt-5.6-sol", ModelPrices(8.0, 20.0)),
    },
    "google": {
        ModelPreset.ECONOMY: ModelChoice("gemini-3.5-flash-lite", ModelPrices(0.3, 2.5)),
        ModelPreset.BALANCED: ModelChoice("gemini-3.8-flash", ModelPrices(0.75, 3.75)),
        ModelPreset.MAX: ModelChoice("gemini-3.1-pro-preview", ModelPrices(4.0, 12.0)),
    },
}
