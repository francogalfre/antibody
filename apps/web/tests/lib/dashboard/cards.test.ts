import { describe, expect, test } from "bun:test";

import {
  buildProjectCards,
  filterProjectCards,
  pickCardTone,
  totalProjects,
} from "@/lib/dashboard/cards";

import type { RepositoryRow } from "@/lib/dashboard/schema";

const REPOSITORIES = [
  { id: 1, owner: "acme", name: "shop", defaultBranch: "main", installationId: 9 },
  { id: 2, owner: "acme", name: "docs", defaultBranch: "trunk", installationId: 9 },
  { id: 3, owner: "zeta", name: "api", defaultBranch: "main", installationId: 8 },
];

const ROWS: RepositoryRow[] = [
  {
    id: "row-1",
    owner: "acme",
    name: "shop",
    auditScore: 61,
    detectedTools: [],
    isActive: true,
    setupPullRequestUrl: "https://github.com/acme/shop/pull/1",
    scheduleKind: "weekly",
    scheduleWeekday: 1,
  },
];

const SOURCES = {
  runSummaries: [
    { repositoryId: "row-1", status: "failed", startedAt: new Date("2026-11-01T00:00:00Z") },
    { repositoryId: "row-1", status: "succeeded", startedAt: new Date("2026-11-20T00:00:00Z") },
  ],
  pullRequestSummaries: [
    { repositoryId: "row-1", state: "open" },
    { repositoryId: "row-1", state: "merged" },
  ],
};

describe("project cards", () => {
  test("a repository without a stored row is inactive and has no activity", () => {
    const [, docs] = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(docs?.isActive).toBe(false);
    expect(docs?.lastRunStatus).toBeNull();
    expect(docs?.defaultBranch).toBe("trunk");
  });

  test("a repository is added only after its setup pull request was opened", () => {
    const [shop, docs] = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(shop?.isAdded).toBe(true);
    expect(docs?.isAdded).toBe(false);
  });

  test("the last run is the most recent one", () => {
    const [shop] = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(shop?.lastRunStatus).toBe("succeeded");
    expect(shop?.openPullRequestCount).toBe(1);
    expect(shop?.pullRequestCount).toBe(2);
  });

  test("the search matches the owner and the name", () => {
    const cards = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(filterProjectCards(cards, "ACME/do", "").map((card) => card.name)).toEqual(["docs"]);
  });

  test("the owner filter keeps only that owner", () => {
    const cards = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(filterProjectCards(cards, "", "zeta").map((card) => card.name)).toEqual(["api"]);
  });

  test("the totals count repositories, active ones and pull requests", () => {
    const cards = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

    expect(totalProjects(cards)).toEqual({
      repositoryCount: 3,
      activeCount: 1,
      pullRequestCount: 2,
    });
  });
});

describe("card tone", () => {
  const [shop, docs] = buildProjectCards(REPOSITORIES, ROWS, SOURCES);

  test("a succeeded last run is immune", () => {
    expect(shop && pickCardTone(shop)).toBe("immune");
  });

  test("a failed last run is a problem", () => {
    expect(shop && pickCardTone({ ...shop, lastRunStatus: "failed" })).toBe("problem");
  });

  test("no run and no score is neutral", () => {
    expect(docs && pickCardTone(docs)).toBe("neutral");
  });

  test("a low score without runs is a problem", () => {
    expect(docs && pickCardTone({ ...docs, auditScore: 30 })).toBe("problem");
  });
});
