import { describe, expect, test } from "bun:test";

import { formatRelativeTime } from "@/utils/format";

const NOW = new Date("2026-11-30T12:00:00Z");

describe("relative time", () => {
  test("under a minute reads just now", () => {
    expect(formatRelativeTime(new Date("2026-11-30T11:59:40Z"), NOW)).toBe("just now");
  });

  test("hours are counted and pluralized", () => {
    expect(formatRelativeTime(new Date("2026-11-30T09:00:00Z"), NOW)).toBe("3 hours ago");
  });

  test("one day reads in the singular", () => {
    expect(formatRelativeTime(new Date("2026-11-29T12:00:00Z"), NOW)).toBe("1 day ago");
  });
});
