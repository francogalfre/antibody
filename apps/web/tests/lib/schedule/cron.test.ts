import { describe, expect, test } from "bun:test";

import { buildScheduleCron } from "@/lib/schedule/cron";
import { describeSchedule } from "@/lib/schedule/describe";

describe("schedule", () => {
  test("a daily schedule runs every day at 06:00 UTC", () => {
    expect(buildScheduleCron({ kind: "daily", weekday: 1 })).toBe("0 6 * * *");
  });

  test("a weekly schedule runs on the chosen weekday", () => {
    expect(buildScheduleCron({ kind: "weekly", weekday: 3 })).toBe("0 6 * * 3");
  });

  test("a manual schedule has no cron expression", () => {
    expect(buildScheduleCron({ kind: "manual", weekday: 1 })).toBeNull();
  });

  test("a weekly schedule is described with the weekday name", () => {
    expect(describeSchedule({ kind: "weekly", weekday: 5 })).toBe("Every Friday at 06:00 UTC.");
  });
});
