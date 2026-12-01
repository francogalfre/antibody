import type { RunScenario } from "@/lib/cost/schema";

export const QUIET_RUN: RunScenario = {
  reader: { inputTokens: 20_000, outputTokens: 2_000 },
  engineer: { inputTokens: 15_000, outputTokens: 3_000 },
  reviewer: { inputTokens: 8_000, outputTokens: 500 },
  judge: { inputTokens: 4_000, outputTokens: 300 },
};

export const BUSY_RUN: RunScenario = {
  reader: { inputTokens: 80_000, outputTokens: 6_000 },
  engineer: { inputTokens: 90_000, outputTokens: 18_000 },
  reviewer: { inputTokens: 36_000, outputTokens: 3_000 },
  judge: { inputTokens: 18_000, outputTokens: 1_500 },
};

export const TOKENS_PER_MILLION = 1_000_000;
export const DAILY_RUNS_PER_MONTH = 30;
export const WEEKLY_RUNS_PER_MONTH = 52 / 12;
