import type { ModelRole, PresetName } from "@/lib/cost/schema";

export const PRESET_NAMES: PresetName[] = ["economy", "balanced", "max"];

export const PRESET_MODELS = {
  economy: {
    reader: "deepseek/deepseek-v4.1-flash",
    engineer: "z-ai/glm-5.3",
    reviewer: "deepseek/deepseek-v4.1-flash",
    judge: "deepseek/deepseek-v4.1-flash",
  },
  balanced: {
    reader: "deepseek/deepseek-v4.1-flash",
    engineer: "moonshotai/kimi-k2.7-code",
    reviewer: "z-ai/glm-5.3",
    judge: "deepseek/deepseek-v4.1-flash",
  },
  max: {
    reader: "qwen/qwen3.8-flash",
    engineer: "deepseek/deepseek-v4-pro",
    reviewer: "x-ai/grok-4.3",
    judge: "qwen/qwen3.8-flash",
  },
} satisfies Record<PresetName, Record<ModelRole, string>>;
