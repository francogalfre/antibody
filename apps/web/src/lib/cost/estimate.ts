import {
  BUSY_RUN,
  DAILY_RUNS_PER_MONTH,
  QUIET_RUN,
  TOKENS_PER_MILLION,
  WEEKLY_RUNS_PER_MONTH,
} from "@/lib/cost/assumptions";
import { findModelPrices } from "@/lib/cost/prices";
import { PRESET_MODELS } from "@/lib/cost/presets";
import { MODEL_ROLES } from "@/lib/cost/schema";

import type { CostEstimate, ModelRole, PresetName, RunScenario } from "@/lib/cost/schema";
import type { ScheduleKind } from "@/lib/schedule/schema";

function priceRole(preset: PresetName, role: ModelRole, scenario: RunScenario): number {
  const prices = findModelPrices(PRESET_MODELS[preset][role]);

  if (!prices) {
    throw new Error(`No price for the ${role} model of the ${preset} preset.`);
  }

  const usage = scenario[role];

  return (
    (usage.inputTokens * prices.inputInDollarsPerMillionTokens +
      usage.outputTokens * prices.outputInDollarsPerMillionTokens) /
    TOKENS_PER_MILLION
  );
}

export function estimateRunCostInDollars(preset: PresetName, scenario: RunScenario): number {
  return MODEL_ROLES.reduce((total, role) => total + priceRole(preset, role, scenario), 0);
}

export function countRunsPerMonth(kind: ScheduleKind): number | null {
  if (kind === "daily") {
    return DAILY_RUNS_PER_MONTH;
  }

  if (kind === "weekly") {
    return WEEKLY_RUNS_PER_MONTH;
  }

  return null;
}

export function estimateCost(preset: PresetName, kind: ScheduleKind): CostEstimate {
  const lowInDollars = estimateRunCostInDollars(preset, QUIET_RUN);
  const highInDollars = estimateRunCostInDollars(preset, BUSY_RUN);
  const runsPerMonth = countRunsPerMonth(kind);

  return {
    perRun: { lowInDollars, highInDollars },
    perMonth:
      runsPerMonth === null
        ? null
        : {
            lowInDollars: lowInDollars * runsPerMonth,
            highInDollars: highInDollars * runsPerMonth,
          },
  };
}
