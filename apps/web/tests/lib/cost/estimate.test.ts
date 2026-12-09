import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { z } from "zod";

import { BUSY_RUN, QUIET_RUN } from "@/lib/cost/assumptions";
import { countRunsPerMonth, estimateCost, estimateRunCostInDollars } from "@/lib/cost/estimate";
import { findModelPrices } from "@/lib/cost/prices";
import { PRESET_MODELS, PRESET_NAMES } from "@/lib/cost/presets";
import { MODEL_ROLES } from "@/lib/cost/schema";

const PLANS_URL = new URL(
  "../../../../../packages/ai/src/antibody/ai/shared/models/plans.json",
  import.meta.url,
);

const planSchema = z.object({
  reader: z.string(),
  engineer: z.string(),
  reviewer: z.string(),
  rough_cost_per_run_in_dollars: z.number(),
});

const plansFileSchema = z.object({
  economy: planSchema,
  balanced: planSchema,
  max: planSchema,
});

describe("cost estimate", () => {
  test("the presets match the plans file the agent reads", () => {
    const file = plansFileSchema.parse(JSON.parse(readFileSync(PLANS_URL, "utf8")));

    for (const preset of PRESET_NAMES) {
      expect(PRESET_MODELS[preset].reader).toBe(file[preset].reader);
      expect(PRESET_MODELS[preset].engineer).toBe(file[preset].engineer);
      expect(PRESET_MODELS[preset].reviewer).toBe(file[preset].reviewer);
      expect(PRESET_MODELS[preset].judge).toBe(file[preset].reader);
    }
  });

  test("every preset model has a price", () => {
    for (const preset of PRESET_NAMES) {
      for (const role of MODEL_ROLES) {
        expect(findModelPrices(PRESET_MODELS[preset][role])).toBeDefined();
      }
    }
  });

  test("a busy run costs more than a quiet one", () => {
    for (const preset of PRESET_NAMES) {
      expect(estimateRunCostInDollars(preset, BUSY_RUN)).toBeGreaterThan(
        estimateRunCostInDollars(preset, QUIET_RUN),
      );
    }
  });

  test("a stronger preset costs more per run", () => {
    const economy = estimateRunCostInDollars("economy", BUSY_RUN);
    const max = estimateRunCostInDollars("max", BUSY_RUN);

    expect(max).toBeGreaterThan(economy);
  });

  test("the economy quiet run is the sum of its role prices", () => {
    const expected =
      (20_000 * 0.12 + 2_000 * 0.48) / 1_000_000 +
      (15_000 * 0.07 + 3_000 * 1.4) / 1_000_000 +
      (8_000 * 0.11 + 500 * 0.38) / 1_000_000 +
      (4_000 * 0.12 + 300 * 0.48) / 1_000_000;

    expect(estimateRunCostInDollars("economy", QUIET_RUN)).toBeCloseTo(expected, 10);
  });

  test("a daily schedule runs thirty times a month", () => {
    expect(countRunsPerMonth("daily")).toBe(30);
  });

  test("a manual schedule has no monthly estimate", () => {
    expect(estimateCost("balanced", "manual").perMonth).toBeNull();
  });

  test("the monthly range scales the per run range by the runs per month", () => {
    const estimate = estimateCost("balanced", "daily");

    expect(estimate.perMonth?.highInDollars).toBeCloseTo(estimate.perRun.highInDollars * 30, 10);
    expect(estimate.perMonth?.lowInDollars).toBeCloseTo(estimate.perRun.lowInDollars * 30, 10);
  });
});
