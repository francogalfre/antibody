import { describe, expect, test } from "bun:test";

import { findAccessibleRepository, selectAccessibleRepositories } from "@/lib/github/access";

import type { GitHubRepository } from "@/lib/github/schema";

function repository(id: number, name: string, canRead: boolean): GitHubRepository {
  return { id, owner: "acme", name, defaultBranch: "main", canRead };
}

describe("repository access", () => {
  test("only repositories in the installation and readable by the user are listed", () => {
    const installation = [
      repository(1, "shop", true),
      repository(2, "secret", true),
      repository(3, "api", true),
    ];
    const user = [
      repository(1, "shop", true),
      repository(3, "api", false),
      repository(9, "other", true),
    ];

    const accessible = selectAccessibleRepositories(installation, user, 7);

    expect(accessible).toEqual([
      { id: 1, owner: "acme", name: "shop", defaultBranch: "main", installationId: 7 },
    ]);
  });

  test("a user with no readable repository sees none", () => {
    expect(selectAccessibleRepositories([repository(1, "shop", true)], [], 7)).toEqual([]);
  });

  test("a repository is found regardless of letter case", () => {
    const accessible = [
      { id: 1, owner: "Acme", name: "Shop", defaultBranch: "main", installationId: 7 },
    ];

    expect(findAccessibleRepository(accessible, "acme", "shop")?.id).toBe(1);
    expect(findAccessibleRepository(accessible, "acme", "missing")).toBeNull();
  });
});
