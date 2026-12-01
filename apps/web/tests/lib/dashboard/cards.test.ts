import { describe, expect, test } from "bun:test";

import { buildProjectCards, filterProjectCards } from "@/lib/dashboard/cards";

import type { RepositoryRow } from "@/lib/dashboard/schema";

const REPOSITORIES = [
  { id: 1, owner: "acme", name: "shop", defaultBranch: "main", installationId: 9 },
  { id: 2, owner: "acme", name: "docs", defaultBranch: "main", installationId: 9 },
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
    scheduleKind: "weekly",
    scheduleWeekday: 1,
  },
];

describe("project cards", () => {
  test("a repository without a stored row is inactive and not diagnosed", () => {
    const [, docs] = buildProjectCards(REPOSITORIES, ROWS);

    expect(docs?.isActive).toBe(false);
    expect(docs?.toolsSummary).toBe("Not diagnosed yet.");
  });

  test("a stored activation is kept", () => {
    const [shop] = buildProjectCards(REPOSITORIES, ROWS);

    expect(shop?.isActive).toBe(true);
    expect(shop?.auditScore).toBe(61);
  });

  test("the search matches the owner and the name", () => {
    const cards = buildProjectCards(REPOSITORIES, ROWS);

    expect(filterProjectCards(cards, "ACME/do", "").map((card) => card.name)).toEqual(["docs"]);
  });

  test("the owner filter keeps only that owner", () => {
    const cards = buildProjectCards(REPOSITORIES, ROWS);

    expect(filterProjectCards(cards, "", "zeta").map((card) => card.name)).toEqual(["api"]);
  });
});
