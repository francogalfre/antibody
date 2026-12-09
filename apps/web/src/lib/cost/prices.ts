import type { ModelPrices } from "@/lib/cost/schema";

const PRICES_BY_MODEL = {
  "deepseek/deepseek-v4.1-flash": {
    inputInDollarsPerMillionTokens: 0.12,
    outputInDollarsPerMillionTokens: 0.48,
  },
  "deepseek/deepseek-v4-pro": {
    inputInDollarsPerMillionTokens: 0.89,
    outputInDollarsPerMillionTokens: 1.51,
  },
  "z-ai/glm-5.3": {
    inputInDollarsPerMillionTokens: 0.07,
    outputInDollarsPerMillionTokens: 1.4,
  },
  "qwen/qwen3.8-flash": {
    inputInDollarsPerMillionTokens: 0.11,
    outputInDollarsPerMillionTokens: 0.38,
  },
  "moonshotai/kimi-k2.7-code": {
    inputInDollarsPerMillionTokens: 0.63,
    outputInDollarsPerMillionTokens: 3.5,
  },
  "google/gemini-3.5-flash-lite": {
    inputInDollarsPerMillionTokens: 0.3,
    outputInDollarsPerMillionTokens: 2.5,
  },
  "anthropic/claude-sonnet-5.5": {
    inputInDollarsPerMillionTokens: 2,
    outputInDollarsPerMillionTokens: 10,
  },
  "x-ai/grok-4.3": {
    inputInDollarsPerMillionTokens: 1.25,
    outputInDollarsPerMillionTokens: 2.5,
  },
} satisfies Record<string, ModelPrices>;

export function findModelPrices(model: string): ModelPrices | undefined {
  return new Map<string, ModelPrices>(Object.entries(PRICES_BY_MODEL)).get(model);
}
