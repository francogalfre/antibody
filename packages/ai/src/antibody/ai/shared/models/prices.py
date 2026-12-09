from antibody.ai.shared.budget.schema import ModelPrices

MODEL_PRICES: dict[str, ModelPrices] = {
    "anthropic/claude-haiku-5.5": ModelPrices(0.5, 2.5),
    "anthropic/claude-sonnet-5.5": ModelPrices(2.0, 10.0),
    "anthropic/claude-opus-5.5": ModelPrices(4.0, 20.0),
    "openai/gpt-6-luna": ModelPrices(0.2, 0.75),
    "openai/gpt-6-sol": ModelPrices(4.0, 15.0),
    "openai/gpt-6.1-sol": ModelPrices(4.0, 15.0),
    "deepseek/deepseek-v4.1-flash": ModelPrices(0.12, 0.48),
    "deepseek/deepseek-v4-pro": ModelPrices(0.89, 1.51),
    "z-ai/glm-5.3": ModelPrices(0.07, 1.40, 0.069),
    "qwen/qwen3.8-flash": ModelPrices(0.11, 0.38),
    "moonshotai/kimi-k2.7-code": ModelPrices(0.63, 3.50),
    "google/gemini-3.5-flash-lite": ModelPrices(0.30, 2.50),
    "x-ai/grok-4.3": ModelPrices(1.25, 2.50, 0.20),
    "zai/glm-5.3": ModelPrices(0.07, 1.40, 0.069),
    "alibaba/qwen3.8-flash": ModelPrices(0.11, 0.38),
    "spacexai/grok-4.3": ModelPrices(1.25, 2.50, 0.20),
    "jev-latest": ModelPrices(0.042, 0.0),
}
