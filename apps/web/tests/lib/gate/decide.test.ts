import { describe, expect, test } from "bun:test";

import { decideRun } from "@/lib/gate/decide";

import type { GateRequest } from "@/lib/gate/schema";

const WEDNESDAY = new Date("2026-12-09T06:00:00Z");

function buildRequest(overrides: Partial<GateRequest> = {}): GateRequest {
  return {
    isActive: true,
    schedule: { kind: "weekly", weekday: 3 },
    eventName: "schedule",
    now: WEDNESDAY,
    ...overrides,
  };
}

describe("run gate", () => {
  test("an inactive repository never runs, even when started by hand", () => {
    const scheduled = decideRun(buildRequest({ isActive: false }));
    const manual = decideRun(buildRequest({ isActive: false, eventName: "workflow_dispatch" }));

    expect(scheduled).toEqual({ shouldRun: false, reason: "inactive" });
    expect(manual).toEqual({ shouldRun: false, reason: "inactive" });
  });

  test("a manual start runs whatever the schedule says", () => {
    const decision = decideRun(
      buildRequest({ eventName: "workflow_dispatch", schedule: { kind: "manual", weekday: 1 } }),
    );

    expect(decision.shouldRun).toBe(true);
  });

  test("a daily schedule runs on every tick", () => {
    const decision = decideRun(buildRequest({ schedule: { kind: "daily", weekday: 1 } }));

    expect(decision.shouldRun).toBe(true);
  });

  test("a weekly schedule runs only on its weekday", () => {
    expect(decideRun(buildRequest()).shouldRun).toBe(true);
    expect(decideRun(buildRequest({ schedule: { kind: "weekly", weekday: 5 } }))).toEqual({
      shouldRun: false,
      reason: "unscheduled",
    });
  });

  test("a manual schedule ignores the daily tick", () => {
    const decision = decideRun(buildRequest({ schedule: { kind: "manual", weekday: 3 } }));

    expect(decision).toEqual({ shouldRun: false, reason: "unscheduled" });
  });
});
