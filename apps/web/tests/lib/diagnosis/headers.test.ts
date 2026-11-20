import { describe, expect, test } from "bun:test";

import { buildDiagnosisHeaders } from "@/lib/diagnosis/headers";

describe("diagnosis headers", () => {
  test("the shared secret is sent as a bearer token", () => {
    const headers = buildDiagnosisHeaders("secret-value");

    expect(headers.Authorization).toBe("Bearer secret-value");
    expect(headers["Content-Type"]).toBe("application/json");
  });
});
