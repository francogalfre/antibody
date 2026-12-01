import { describe, expect, test } from "bun:test";

import { buildChecklist, buildOnboardingSteps, isOnboardingComplete } from "@/lib/onboarding/steps";

const EMPTY = { hasRepositories: false, hasActiveRepository: false, hasKey: false, hasRun: false };

describe("onboarding", () => {
  test("a new user starts at the install step", () => {
    const steps = buildOnboardingSteps(EMPTY);

    expect(steps.find((step) => step.state === "current")?.id).toBe("install");
    expect(steps.filter((step) => step.state === "done")).toHaveLength(0);
  });

  test("with repositories the next step is to turn one on", () => {
    const steps = buildOnboardingSteps({ ...EMPTY, hasRepositories: true });

    expect(steps.find((step) => step.state === "current")?.id).toBe("activate");
  });

  test("an active repository without a key points at the key step", () => {
    const steps = buildOnboardingSteps({
      ...EMPTY,
      hasRepositories: true,
      hasActiveRepository: true,
    });

    expect(steps.find((step) => step.state === "current")?.id).toBe("key");
  });

  test("everything done is complete", () => {
    expect(
      isOnboardingComplete({
        hasRepositories: true,
        hasActiveRepository: true,
        hasKey: true,
        hasRun: true,
      }),
    ).toBe(true);
  });

  test("the checklist marks the key and workflow as missing until they exist", () => {
    const items = buildChecklist({
      isActive: true,
      hasKey: false,
      hasRun: false,
      scheduleLabel: "Every Monday at 06:00 UTC.",
    });

    expect(items.filter((item) => !item.isDone).map((item) => item.id)).toEqual([
      "key",
      "workflow",
    ]);
  });
});
