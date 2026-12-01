import { describe, expect, test } from "bun:test";

import { configurationSchema } from "@antibody/contracts/configuration";

import { FormFailureError } from "@/lib/forms/failure";
import { resolveApiUrl } from "@/lib/setup/deployment";
import { MINIMUM_BUDGET_IN_DOLLARS, setupFormSchema } from "@/lib/setup/schema";

const VALID_FORM = {
  owner: "acme",
  name: "shop",
  agents: ["pi"],
  scheduleKind: "weekly",
  scheduleWeekday: "1",
  modelProvider: "openrouter",
  modelPreset: "economy",
  budgetInDollars: "1",
  isTrialEnabled: false,
  isStatisticsOptedIn: false,
};

describe("setup deployment", () => {
  test("an https address becomes the api origin", () => {
    expect(resolveApiUrl("https://antibody.example/path")).toBe("https://antibody.example");
  });

  test("a local http address is refused with a clear message", () => {
    expect(() => resolveApiUrl("http://localhost:3000")).toThrow(FormFailureError);
  });

  test("a value that is not a url is refused", () => {
    expect(() => resolveApiUrl("not a url")).toThrow(FormFailureError);
  });
});

describe("setup budget", () => {
  test("a budget below the minimum is rejected", () => {
    const parsed = setupFormSchema.safeParse({
      ...VALID_FORM,
      budgetInDollars: String(MINIMUM_BUDGET_IN_DOLLARS / 2),
    });

    expect(parsed.success).toBe(false);
  });

  test("the minimum budget is accepted", () => {
    const parsed = setupFormSchema.safeParse({
      ...VALID_FORM,
      budgetInDollars: String(MINIMUM_BUDGET_IN_DOLLARS),
    });

    expect(parsed.success).toBe(true);
  });

  test("the form minimum is accepted by the engine configuration", () => {
    const parsed = configurationSchema.safeParse({
      budget_in_dollars_per_run: MINIMUM_BUDGET_IN_DOLLARS,
    });

    expect(parsed.success).toBe(true);
  });

  test("a budget the form rejects is rejected by the engine configuration too", () => {
    const parsed = configurationSchema.safeParse({
      budget_in_dollars_per_run: MINIMUM_BUDGET_IN_DOLLARS / 2,
    });

    expect(parsed.success).toBe(false);
  });
});
