import { describe, expect, test } from "bun:test";
import { Octokit } from "@octokit/core";

import { SetupBranchConflictError } from "@/lib/setup/branch";
import { openSetupPullRequest } from "@/lib/setup/pullrequest";

import type { SetupPullRequestRequest } from "@/lib/setup/schema";

const BOT_LOGIN = "antibody-app[bot]";
const DEFAULT_SHA = "d".repeat(40);
const BRANCH_SHA = "b".repeat(40);
const NEW_COMMIT_SHA = "c".repeat(40);
const PULL_REQUEST_URL = "https://github.com/acme/shop/pull/1";
const REPOSITORY_PATH = "/repos/acme/shop";

const REQUEST: SetupPullRequestRequest = {
  botLogin: BOT_LOGIN,
  owner: "acme",
  name: "shop",
  files: [
    { path: ".github/workflows/antibody.yml", content: "name: antibody\n" },
    { path: ".antibody/config.yml", content: "supported_agents: [codex]\n" },
  ],
  title: "Antibody: add the setup workflow",
  body: "body",
};

type RecordedCall = {
  method: string;
  path: string;
  body: unknown;
};

type CommitAuthor = {
  author: { login: string };
  committer: { login: string };
};

type Scenario = {
  branchHead: string | null;
  comparison: { ahead_by: number; commits: CommitAuthor[] };
  openPullRequests: { html_url: string }[];
};

function answer(call: RecordedCall, scenario: Scenario) {
  const route = `${call.method} ${call.path.replace(REPOSITORY_PATH, "")}`;

  if (route === "GET ") {
    return { default_branch: "main" };
  }

  if (route === "GET /git/ref/heads/main") {
    return { object: { sha: DEFAULT_SHA } };
  }

  if (route.startsWith("GET /git/matching-refs/")) {
    return scenario.branchHead
      ? [{ ref: "refs/heads/antibody/setup", object: { sha: scenario.branchHead } }]
      : [];
  }

  if (route.startsWith("GET /compare/")) {
    return scenario.comparison;
  }

  if (route.startsWith("GET /git/commits/")) {
    return { tree: { sha: "t".repeat(40) } };
  }

  if (route === "POST /git/trees") {
    return { sha: "e".repeat(40) };
  }

  if (route === "POST /git/commits") {
    return { sha: NEW_COMMIT_SHA };
  }

  if (route === "GET /pulls") {
    return scenario.openPullRequests;
  }

  if (route === "POST /pulls") {
    return { html_url: PULL_REQUEST_URL };
  }

  return {};
}

function createClient(scenario: Scenario, calls: RecordedCall[]): Octokit {
  const fakeFetch = async (input: Request | string | URL, init?: RequestInit) => {
    const url = new URL(input instanceof Request ? input.url : input.toString());
    const body = init?.body ? JSON.parse(String(init.body)) : null;
    const call = { method: init?.method ?? "GET", path: decodeURIComponent(url.pathname), body };

    calls.push(call);

    return new Response(JSON.stringify(answer(call, scenario)), {
      status: 200,
      headers: { "content-type": "application/json" },
    });
  };

  return new Octokit({ request: { fetch: fakeFetch } });
}

function buildScenario(overrides: Partial<Scenario>): Scenario {
  return {
    branchHead: null,
    comparison: { ahead_by: 0, commits: [] },
    openPullRequests: [],
    ...overrides,
  };
}

function findCalls(calls: RecordedCall[], method: string, suffix: string): RecordedCall[] {
  return calls.filter((call) => call.method === method && call.path.endsWith(suffix));
}

describe("setup pull request", () => {
  test("a first run writes both files in one commit on a new branch", async () => {
    const calls: RecordedCall[] = [];

    const url = await openSetupPullRequest(createClient(buildScenario({}), calls), REQUEST);

    expect(url).toBe(PULL_REQUEST_URL);
    expect(findCalls(calls, "POST", "/git/trees")).toHaveLength(1);
    expect(findCalls(calls, "POST", "/git/commits")).toHaveLength(1);
    expect(findCalls(calls, "POST", "/git/refs")).toHaveLength(1);
    expect(findCalls(calls, "PUT", "/contents/.antibody/config.yml")).toHaveLength(0);
    expect(findCalls(calls, "POST", "/git/commits")[0]?.body).toMatchObject({
      parents: [DEFAULT_SHA],
    });
  });

  test("a rerun on a branch owned by the app adds a commit without forcing", async () => {
    const calls: RecordedCall[] = [];
    const scenario = buildScenario({
      branchHead: BRANCH_SHA,
      comparison: {
        ahead_by: 1,
        commits: [{ author: { login: BOT_LOGIN }, committer: { login: BOT_LOGIN } }],
      },
      openPullRequests: [{ html_url: PULL_REQUEST_URL }],
    });

    await openSetupPullRequest(createClient(scenario, calls), REQUEST);

    expect(findCalls(calls, "POST", "/git/commits")[0]?.body).toMatchObject({
      parents: [BRANCH_SHA],
    });
    expect(findCalls(calls, "PATCH", "/git/refs/heads/antibody/setup")[0]?.body).toMatchObject({
      force: false,
    });
    expect(findCalls(calls, "POST", "/pulls")).toHaveLength(0);
  });

  test("a branch that is not ahead of the default branch restarts from it", async () => {
    const calls: RecordedCall[] = [];
    const scenario = buildScenario({ branchHead: BRANCH_SHA });

    await openSetupPullRequest(createClient(scenario, calls), REQUEST);

    expect(findCalls(calls, "POST", "/git/commits")[0]?.body).toMatchObject({
      parents: [DEFAULT_SHA],
    });
    expect(findCalls(calls, "PATCH", "/git/refs/heads/antibody/setup")[0]?.body).toMatchObject({
      force: false,
    });
  });

  test("a branch with commits from someone else is refused", async () => {
    const calls: RecordedCall[] = [];
    const scenario = buildScenario({
      branchHead: BRANCH_SHA,
      comparison: {
        ahead_by: 1,
        commits: [{ author: { login: "someone" }, committer: { login: "someone" } }],
      },
    });

    expect(openSetupPullRequest(createClient(scenario, calls), REQUEST)).rejects.toBeInstanceOf(
      SetupBranchConflictError,
    );
    expect(findCalls(calls, "PATCH", "/git/refs/heads/antibody/setup")).toHaveLength(0);
  });

  test("a branch with more commits than the comparison lists is refused", async () => {
    const calls: RecordedCall[] = [];
    const scenario = buildScenario({
      branchHead: BRANCH_SHA,
      comparison: {
        ahead_by: 250,
        commits: [{ author: { login: BOT_LOGIN }, committer: { login: BOT_LOGIN } }],
      },
    });

    expect(openSetupPullRequest(createClient(scenario, calls), REQUEST)).rejects.toBeInstanceOf(
      SetupBranchConflictError,
    );
  });
});
