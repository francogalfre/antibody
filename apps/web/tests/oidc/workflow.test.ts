import { describe, expect, test } from "bun:test";

import { isAgentJob } from "@/oidc/workflow";

import type { ActionsClaims } from "@/oidc/schema";

function buildClaims(environment: string | undefined): ActionsClaims {
  return {
    repository: "acme/widgets",
    repository_owner: "acme",
    repository_owner_id: 7,
    job_workflow_ref: "acme/widgets/.github/workflows/antibody.yml@refs/heads/main",
    event_name: "schedule",
    environment,
  };
}

describe("agent job detection", () => {
  test("the agent environment is accepted", () => {
    expect(isAgentJob(buildClaims("antibody-agent"))).toBe(true);
  });

  test("the publish job without an environment is rejected", () => {
    expect(isAgentJob(buildClaims(undefined))).toBe(false);
  });

  test("another environment is rejected", () => {
    expect(isAgentJob(buildClaims("production"))).toBe(false);
  });
});
