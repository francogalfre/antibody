import { describe, expect, test } from "bun:test";

import { issuePublishToken } from "@/lib/publish/issue";
import { createPublishLimiter } from "@/lib/publish/limiter";

import type { TokenRequest } from "@/lib/github/schema";
import type { ActionsClaims } from "@/lib/oidc/schema";
import type {
  InstallationLookup,
  PublishDependencies,
  PublishLogFields,
} from "@/lib/publish/schema";

const SECRET_TOKEN = "ghs_secret_value";
const REPOSITORY = "acme/shop";

const CLAIMS: ActionsClaims = {
  repository: REPOSITORY,
  repository_id: 1,
  repository_owner: "acme",
  repository_owner_id: 2,
  job_workflow_ref: `${REPOSITORY}/.github/workflows/antibody.yml@refs/heads/main`,
  event_name: "schedule",
  runner_environment: "github-hosted",
  environment: "antibody-publish",
};

function authenticateWith(claims: ActionsClaims): PublishDependencies["authenticate"] {
  return async () => ({ isAuthenticated: true, claims });
}

type Harness = {
  dependencies: PublishDependencies;
  mintRequests: TokenRequest[];
  logs: { event: string; fields: PublishLogFields }[];
};

function rejectWith(status: number): PublishDependencies["authenticate"] {
  return async () => ({
    isAuthenticated: false,
    response: Response.json({ error: "rejected" }, { status }),
  });
}

function buildHarness(
  overrides: Partial<PublishDependencies> = {},
  installation: InstallationLookup | null = { installationId: 77, isActive: true },
): Harness {
  const mintRequests: TokenRequest[] = [];
  const logs: Harness["logs"] = [];

  const dependencies: PublishDependencies = {
    authenticate: async () => ({ isAuthenticated: true, claims: CLAIMS }),
    findInstallation: async () => installation,
    mintCredential: async (request) => {
      mintRequests.push(request);

      return { token: SECRET_TOKEN, expiresAt: "2026-11-24T12:00:00Z" };
    },
    limiter: createPublishLimiter(() => 0),
    logger: { info: (event, fields) => logs.push({ event, fields }) },
    ...overrides,
  };

  return { dependencies, mintRequests, logs };
}

function buildRequest(body: Record<string, string | number>): Request {
  return new Request("https://antibody.test/api/keys/github", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

describe("publish token route", () => {
  test("an installed repository gets a token limited to two permissions and one repository", async () => {
    const { dependencies, mintRequests } = buildHarness();

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(200);
    expect(response.headers.get("cache-control")).toBe("no-store");
    expect(await response.json()).toEqual({
      token: SECRET_TOKEN,
      expires_at: "2026-11-24T12:00:00Z",
    });
    expect(mintRequests).toEqual([
      {
        installationId: 77,
        permissions: { contents: "write", pull_requests: "write" },
        repositoryName: "shop",
      },
    ]);
  });

  test("the agent environment is rejected", async () => {
    const { dependencies, mintRequests } = buildHarness({
      authenticate: authenticateWith({ ...CLAIMS, environment: "antibody-agent" }),
    });

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(403);
    expect(mintRequests).toHaveLength(0);
  });

  test("a token without an environment is rejected", async () => {
    const { dependencies, mintRequests } = buildHarness({
      authenticate: authenticateWith({ ...CLAIMS, environment: undefined }),
    });

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(403);
    expect(mintRequests).toHaveLength(0);
  });

  test("a body repository different from the claim is rejected", async () => {
    const { dependencies, mintRequests } = buildHarness();

    const response = await issuePublishToken(
      buildRequest({ repository: "acme/other" }),
      dependencies,
    );

    expect(response.status).toBe(403);
    expect(mintRequests).toHaveLength(0);
  });

  test("a body that is not a repository is a bad request", async () => {
    const { dependencies } = buildHarness();

    const response = await issuePublishToken(buildRequest({ repository: 3 }), dependencies);

    expect(response.status).toBe(400);
  });

  test("an invalid token is rejected before anything is minted", async () => {
    const { dependencies, mintRequests } = buildHarness({ authenticate: rejectWith(401) });

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(401);
    expect(mintRequests).toHaveLength(0);
  });

  test("a repository without the app gets a 404", async () => {
    const { dependencies, mintRequests } = buildHarness({}, null);

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(404);
    expect(mintRequests).toHaveLength(0);
  });

  test("an inactive repository gets a 409 and no token", async () => {
    const { dependencies, mintRequests } = buildHarness(
      {},
      { installationId: 77, isActive: false },
    );

    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(409);
    expect(mintRequests).toHaveLength(0);
  });

  test("requests beyond the limit get a 429", async () => {
    const { dependencies } = buildHarness({ limiter: createPublishLimiter(() => 0, 1) });

    await issuePublishToken(buildRequest({ repository: REPOSITORY }), dependencies);
    const response = await issuePublishToken(
      buildRequest({ repository: REPOSITORY }),
      dependencies,
    );

    expect(response.status).toBe(429);
  });

  test("the token never appears in the logs", async () => {
    const { dependencies, logs } = buildHarness();

    await issuePublishToken(buildRequest({ repository: REPOSITORY }), dependencies);

    expect(logs).toHaveLength(1);
    expect(JSON.stringify(logs)).not.toContain(SECRET_TOKEN);
  });
});
