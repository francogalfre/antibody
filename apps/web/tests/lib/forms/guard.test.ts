import { describe, expect, test } from "bun:test";

import { FormFailureError } from "@/lib/forms/failure";
import { runAuthorizedAction } from "@/lib/forms/guard";
import { SUCCESS_FORM_STATE } from "@/lib/forms/state";
import { apiKeyFormSchema } from "@/lib/keys/schema";

describe("form actions", () => {
  test("a known failure becomes an error state", async () => {
    const state = await runAuthorizedAction(async () => {
      throw new FormFailureError("Only an owner can change this.");
    });

    expect(state).toEqual({ error: "Only an owner can change this." });
  });

  test("an unexpected error is not swallowed", async () => {
    const run = runAuthorizedAction(async () => {
      throw new Error("database down");
    });

    expect(run).rejects.toThrow("database down");
  });

  test("a completed action returns the success state", async () => {
    expect(await runAuthorizedAction(async () => {})).toEqual(SUCCESS_FORM_STATE);
  });

  test("a short api key is reported instead of thrown", () => {
    const parsed = apiKeyFormSchema.safeParse({
      owner: "acme",
      provider: "openrouter",
      apiKey: "x",
    });

    expect(parsed.success).toBe(false);
  });
});
