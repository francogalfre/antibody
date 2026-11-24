from pydantic_ai.settings import ModelSettings

from antibody.contracts.configuration.enums import ModelPreset, ModelProvider

PROVIDER_PREFIXES: dict[ModelProvider, str] = {
    ModelProvider.OPENROUTER: "openrouter",
    ModelProvider.VERCEL_AI_GATEWAY: "vercel",
}
PRESET_FILE_NAME = "presets.json"
ENGINEER_MODEL_SETTINGS: dict[ModelPreset, ModelSettings] = {
    ModelPreset.ECONOMY: ModelSettings(thinking="low"),
    ModelPreset.BALANCED: ModelSettings(thinking="high"),
    ModelPreset.MAX: ModelSettings(thinking="high"),
}
ENGINEER_OUTPUT_TOKENS_LIMIT: dict[ModelPreset, int] = {
    ModelPreset.ECONOMY: 4_000,
    ModelPreset.BALANCED: 8_000,
    ModelPreset.MAX: 8_000,
}
REVIEWER_MODEL_SETTINGS = ModelSettings(thinking=False)
MODEL_NAME_SEPARATOR = ":"
DECISION_MODEL_PREFIX = "typesafe"
DEFAULT_DECISION_MODEL = "typesafe:jev-latest"
