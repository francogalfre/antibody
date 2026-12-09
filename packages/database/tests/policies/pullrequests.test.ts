import { beforeAll, describe, expect, test } from "bun:test";
import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { organizations } from "@antibody/database/schema/organizations";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { repositories } from "@antibody/database/schema/repositories";

import { APPLICATION_ROLE, createMigratedDatabase } from "@antibody/database/tests/pglite/create";

const { client, database } = await createMigratedDatabase();

async function seedPullRequest(githubAccountId: number): Promise<string> {
  const [organization] = await database
    .insert(organizations)
    .values({ githubAccountId, githubLogin: `organization-${githubAccountId}` })
    .returning();

  const organizationId = organization?.id ?? "";

  const [installation] = await database
    .insert(installations)
    .values({ organizationId, githubInstallationId: githubAccountId })
    .returning();

  const [repository] = await database
    .insert(repositories)
    .values({
      organizationId,
      installationId: installation?.id ?? "",
      githubId: githubAccountId,
      owner: `owner-${githubAccountId}`,
      name: "repository",
    })
    .returning();

  await database.insert(pullRequests).values({
    organizationId,
    repositoryId: repository?.id ?? "",
    number: 7,
    url: `https://github.com/owner-${githubAccountId}/repository/pull/7`,
    rung: "lint_rule",
    riskTier: "standard",
  });

  return organizationId;
}

let organizationA = "";
let organizationB = "";

beforeAll(async () => {
  organizationA = await seedPullRequest(31);
  organizationB = await seedPullRequest(32);
  await client.exec(`SET ROLE ${APPLICATION_ROLE}`);
});

describe("pull request sync columns", () => {
  test("a new pull request has no title, branch or sync date and is open", async () => {
    const [row] = await runWithinOrganization(database, organizationA, (tx) =>
      tx.select().from(pullRequests),
    );

    expect(row?.state).toBe("open");
    expect(row?.title).toBeNull();
    expect(row?.syncedAt).toBeNull();
  });

  test("an organization can sync its own pull request", async () => {
    const syncedAt = new Date("2026-12-09T12:00:00.000Z");

    await runWithinOrganization(database, organizationA, (tx) =>
      tx
        .update(pullRequests)
        .set({ state: "merged", title: "Antibody: x", branch: "antibody/x", syncedAt })
        .where(eq(pullRequests.number, 7)),
    );

    const [row] = await runWithinOrganization(database, organizationA, (tx) =>
      tx.select().from(pullRequests),
    );

    expect(row?.state).toBe("merged");
    expect(row?.branch).toBe("antibody/x");
  });

  test("an organization cannot sync the pull request of another one", async () => {
    await runWithinOrganization(database, organizationA, (tx) =>
      tx.update(pullRequests).set({ state: "closed" }),
    );

    const rows = await runWithinOrganization(database, organizationB, (tx) =>
      tx.select().from(pullRequests),
    );

    expect(rows.map((row) => row.state)).toEqual(["open"]);
  });
});
