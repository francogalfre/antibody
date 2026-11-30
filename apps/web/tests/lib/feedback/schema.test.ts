import { describe, expect, test } from "bun:test";

import { feedbackFormSchema } from "@/lib/feedback/schema";

const RUN_ID = "0b6f3c2a-6f1e-4c0e-9a4b-2d3c1e5f7a90";

describe("feedback form", () => {
  test("a message shorter than the minimum is refused", () => {
    const parsed = feedbackFormSchema.safeParse({
      owner: "acme",
      name: "widgets",
      runId: RUN_ID,
      message: "too short",
    });

    expect(parsed.success).toBe(false);
  });

  test("a run id that is not an identifier is refused", () => {
    const parsed = feedbackFormSchema.safeParse({
      owner: "acme",
      name: "widgets",
      runId: "not-a-run",
      message: "The description is clear and useful.",
    });

    expect(parsed.success).toBe(false);
  });

  test("a complete feedback form is accepted and trimmed", () => {
    const parsed = feedbackFormSchema.safeParse({
      owner: "acme",
      name: "widgets",
      runId: RUN_ID,
      message: "   The description is clear and useful.   ",
    });

    expect(parsed.success && parsed.data.message).toBe("The description is clear and useful.");
  });
});
