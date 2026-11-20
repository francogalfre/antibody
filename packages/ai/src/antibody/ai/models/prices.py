from antibody.ai.budget.schema import ModelPrices

MODEL_PRICES: dict[str, ModelPrices] = {
    "anthropic/claude-haiku-5.5": ModelPrices(0.5, 2.5),
    "anthropic/claude-sonnet-5.5": ModelPrices(2.0, 10.0),
    "anthropic/claude-opus-5.5": ModelPrices(4.0, 20.0),
    "openai/gpt-6-luna": ModelPrices(0.2, 0.75),
    "openai/gpt-6-sol": ModelPrices(4.0, 15.0),
    "openai/gpt-6.1-sol": ModelPrices(4.0, 15.0),
    "jev-latest": ModelPrices(0.042, 0.0),
}
