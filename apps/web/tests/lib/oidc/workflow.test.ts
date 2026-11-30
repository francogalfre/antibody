import { describe, expect, test } from "bun:test";

import { isAgentJob, isPinnedToDefaultBranch, isPublishJob } from "@/lib/oidc/workflow";

import type { ActionsClaims } from "@/lib/oidc/schema";

function buildClaims(environment: string | undefined): ActionsClaims {
  return {
    repository: "acme/widgets",
    repository_id: 99,
    repository_owner: "acme",
    repository_owner_id: 7,
    job_workflow_ref: "acme/widgets/.github/workflows/antibody.yml@refs/heads/main",
    event_name: "schedule",
    runner_environment: "github-hosted",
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

  test("the publish environment is not the agent job", () => {
    expect(isAgentJob(buildClaims("antibody-publish"))).toBe(false);
  });
});

describe("publish job detection", () => {
  test("the publish environment is accepted", () => {
    expect(isPublishJob(buildClaims("antibody-publish"))).toBe(true);
  });

  test("the agent environment is rejected", () => {
    expect(isPublishJob(buildClaims("antibody-agent"))).toBe(false);
  });

  test("a missing environment is rejected", () => {
    expect(isPublishJob(buildClaims(undefined))).toBe(false);
  });
});

describe("default branch pinning", () => {
  test("the workflow on the default branch is accepted", () => {
    expect(isPinnedToDefaultBranch(buildClaims(undefined), "main")).toBe(true);
  });

  test("the workflow on another branch is rejected", () => {
    expect(isPinnedToDefaultBranch(buildClaims(undefined), "trunk")).toBe(false);
  });

  test("a tag reference is rejected", () => {
    const claims = {
      ...buildClaims(undefined),
      job_workflow_ref: "acme/widgets/.github/workflows/antibody.yml@refs/tags/main",
    };

    expect(isPinnedToDefaultBranch(claims, "main")).toBe(false);
  });
});
