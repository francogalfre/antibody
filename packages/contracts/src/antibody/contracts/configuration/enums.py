from enum import StrEnum


class ModelPreset(StrEnum):
    ECONOMY = "economy"
    BALANCED = "balanced"
    MAX = "max"


class ModelProvider(StrEnum):
    OPENROUTER = "openrouter"
    VERCEL_AI_GATEWAY = "vercel_ai_gateway"


class SupportedAgent(StrEnum):
    CLAUDE_CODE = "claude_code"
    CODEX = "codex"
    CURSOR = "cursor"
    PI = "pi"
    COPILOT = "copilot"
