import { describe, expect, test } from "bun:test";

import { DIAGNOSIS_PERMISSIONS, SETUP_PERMISSIONS } from "@/lib/github/permissions";
import { buildTokenParameters } from "@/lib/github/token";

describe("installation token request", () => {
  test("a diagnosis token is read only and scoped to one repository", () => {
    expect(buildTokenParameters(5, DIAGNOSIS_PERMISSIONS, "shop")).toEqual({
      installation_id: 5,
      permissions: {
        contents: "read",
        pull_requests: "read",
        checks: "read",
        metadata: "read",
      },
      repositories: ["shop"],
    });
  });

  test("a setup token can write contents, pull requests and the workflow file only", () => {
    const parameters = buildTokenParameters(5, SETUP_PERMISSIONS, "shop");

    expect(parameters.permissions).toEqual({
      contents: "write",
      pull_requests: "write",
      workflows: "write",
      metadata: "read",
    });
    expect(parameters.repositories).toEqual(["shop"]);
  });

  test("a listing token names no repository", () => {
    expect(buildTokenParameters(5, { metadata: "read" })).toEqual({
      installation_id: 5,
      permissions: { metadata: "read" },
    });
  });
});
