from pydantic_ai.settings import ModelSettings

from antibody.contracts.configuration.enums import ModelProvider

PROVIDER_PREFIXES: dict[ModelProvider, str] = {
    ModelProvider.OPENROUTER: "openrouter",
    ModelProvider.VERCEL_AI_GATEWAY: "vercel",
}
GATEWAY_VENDOR_NAMES: dict[ModelProvider, dict[str, str]] = {
    ModelProvider.OPENROUTER: {},
    ModelProvider.VERCEL_AI_GATEWAY: {"z-ai": "zai", "qwen": "alibaba", "x-ai": "spacexai"},
}
ECONOMY_PLAN_NAME = "economy"
ENGINEER_MODEL_SETTINGS_BY_PLAN: dict[str, ModelSettings] = {
    ECONOMY_PLAN_NAME: ModelSettings(thinking="low"),
}
DEFAULT_ENGINEER_MODEL_SETTINGS = ModelSettings(thinking="high")
ENGINEER_OUTPUT_TOKENS_LIMIT_BY_PLAN: dict[str, int] = {ECONOMY_PLAN_NAME: 4_000}
DEFAULT_ENGINEER_OUTPUT_TOKENS_LIMIT = 8_000
REVIEWER_MODEL_SETTINGS = ModelSettings(thinking=False)
MODEL_NAME_SEPARATOR = ":"
MODEL_ID_SEPARATOR = "/"
DECISION_MODEL_PREFIX = "typesafe"
DEFAULT_DECISION_MODEL = "typesafe:jev-latest"
