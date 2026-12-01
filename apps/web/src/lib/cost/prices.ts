import type { ModelPrices } from "@/lib/cost/schema";

const PRICES_BY_MODEL = {
  "deepseek/deepseek-v4.1-flash": {
    inputInDollarsPerMillionTokens: 0.051,
    outputInDollarsPerMillionTokens: 0.203,
  },
  "deepseek/deepseek-v4-pro": {
    inputInDollarsPerMillionTokens: 1.28,
    outputInDollarsPerMillionTokens: 2.56,
  },
  "z-ai/glm-5.3": {
    inputInDollarsPerMillionTokens: 0.07,
    outputInDollarsPerMillionTokens: 1.4,
  },
  "qwen/qwen3.8-flash": {
    inputInDollarsPerMillionTokens: 0.15,
    outputInDollarsPerMillionTokens: 0.47,
  },
  "moonshotai/kimi-k2.7-code": {
    inputInDollarsPerMillionTokens: 0.6,
    outputInDollarsPerMillionTokens: 3,
  },
  "x-ai/grok-4.3": {
    inputInDollarsPerMillionTokens: 1.25,
    outputInDollarsPerMillionTokens: 2.5,
  },
} satisfies Record<string, ModelPrices>;

export function findModelPrices(model: string): ModelPrices | undefined {
  return new Map<string, ModelPrices>(Object.entries(PRICES_BY_MODEL)).get(model);
}
