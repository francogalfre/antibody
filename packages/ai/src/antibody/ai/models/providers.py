from pydantic_ai.settings import ModelSettings

from antibody.contracts.configuration.enums import ModelProvider

PROVIDER_PREFIXES: dict[ModelProvider, str] = {
    ModelProvider.OPENROUTER: "openrouter",
    ModelProvider.VERCEL_AI_GATEWAY: "vercel",
}
PRESET_FILE_NAME = "presets.json"
ENGINEER_MODEL_SETTINGS = ModelSettings(thinking="high")
REVIEWER_MODEL_SETTINGS = ModelSettings(thinking="low")
MODEL_NAME_SEPARATOR = ":"
DECISION_MODEL_PREFIX = "typesafe"
DEFAULT_DECISION_MODEL = "typesafe:jev-latest"
