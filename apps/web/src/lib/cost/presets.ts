import type { ModelRole, PresetName } from "@/lib/cost/schema";

export const PRESET_NAMES: PresetName[] = ["economy", "balanced", "max"];

export const PRESET_MODELS = {
  economy: {
    reader: "deepseek/deepseek-v4.1-flash",
    engineer: "z-ai/glm-5.3",
    reviewer: "qwen/qwen3.8-flash",
    judge: "deepseek/deepseek-v4.1-flash",
  },
  balanced: {
    reader: "qwen/qwen3.8-flash",
    engineer: "moonshotai/kimi-k2.7-code",
    reviewer: "deepseek/deepseek-v4-pro",
    judge: "qwen/qwen3.8-flash",
  },
  max: {
    reader: "google/gemini-3.5-flash-lite",
    engineer: "anthropic/claude-sonnet-5.5",
    reviewer: "x-ai/grok-4.3",
    judge: "google/gemini-3.5-flash-lite",
  },
} satisfies Record<PresetName, Record<ModelRole, string>>;
