import { describe, expect, test } from "bun:test";

import { describeSchedule } from "@/lib/schedule/describe";

describe("schedule", () => {
  test("a weekly schedule is described with the weekday name", () => {
    expect(describeSchedule({ kind: "weekly", weekday: 5 })).toBe("Every Friday at 06:00 UTC.");
  });
});
