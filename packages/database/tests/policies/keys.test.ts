import { beforeAll, describe, expect, test } from "bun:test";
import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { apiKeys } from "@antibody/database/schema/keys";
import { organizations } from "@antibody/database/schema/organizations";
import { repositories } from "@antibody/database/schema/repositories";

import { APPLICATION_ROLE, createMigratedDatabase } from "@antibody/database/tests/pglite/create";

const { client, database } = await createMigratedDatabase();

const ENCRYPTED = {
  lastFour: "wxyz",
  ciphertext: "c",
  wrappedDataKey: "w",
  initializationVector: "i",
  authenticationTag: "t",
  keyId: "k",
};

type Seed = { organizationId: string; repositoryIds: string[] };

async function seedOrganization(githubAccountId: number): Promise<Seed> {
  const [organization] = await database
    .insert(organizations)
    .values({ githubAccountId, githubLogin: `organization-${githubAccountId}` })
    .returning();

  const organizationId = organization?.id ?? "";

  const [installation] = await database
    .insert(installations)
    .values({ organizationId, githubInstallationId: githubAccountId })
    .returning();

  const created = await database
    .insert(repositories)
    .values(
      [0, 1].map((offset) => ({
        organizationId,
        installationId: installation?.id ?? "",
        githubId: githubAccountId * 10 + offset,
        owner: `owner-${githubAccountId}`,
        name: `repository-${offset}`,
      })),
    )
    .returning();

  const repositoryIds = created.map((repository) => repository.id);

  return { organizationId, repositoryIds };
}

let seedA: Seed;
let seedB: Seed;

beforeAll(async () => {
  seedA = await seedOrganization(31);
  seedB = await seedOrganization(32);
  await client.exec(`SET ROLE ${APPLICATION_ROLE}`);
});

describe("repository scoped model keys", () => {
  test("an organization key and a repository key coexist for one provider", async () => {
    await runWithinOrganization(database, seedA.organizationId, async (tx) => {
      await tx
        .insert(apiKeys)
        .values({ organizationId: seedA.organizationId, provider: "openrouter", ...ENCRYPTED });
      await tx.insert(apiKeys).values({
        organizationId: seedA.organizationId,
        repositoryId: seedA.repositoryIds[0],
        provider: "openrouter",
        ...ENCRYPTED,
      });
    });

    const rows = await runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx.select().from(apiKeys),
    );

    expect(rows).toHaveLength(2);
  });

  test("a second organization key for the same provider is rejected", async () => {
    const insert = runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx
        .insert(apiKeys)
        .values({ organizationId: seedA.organizationId, provider: "openrouter", ...ENCRYPTED }),
    );

    expect(insert).rejects.toThrow();
  });

  test("a second key for the same repository and provider is rejected", async () => {
    const insert = runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx.insert(apiKeys).values({
        organizationId: seedA.organizationId,
        repositoryId: seedA.repositoryIds[0],
        provider: "openrouter",
        ...ENCRYPTED,
      }),
    );

    expect(insert).rejects.toThrow();
  });

  test("another repository of the same organization can have its own key", async () => {
    await runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx.insert(apiKeys).values({
        organizationId: seedA.organizationId,
        repositoryId: seedA.repositoryIds[1],
        provider: "openrouter",
        ...ENCRYPTED,
      }),
    );

    const rows = await runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx
        .select()
        .from(apiKeys)
        .where(eq(apiKeys.repositoryId, seedA.repositoryIds[1] ?? "")),
    );

    expect(rows).toHaveLength(1);
  });

  test("another organization reads none of these keys", async () => {
    const rows = await runWithinOrganization(database, seedB.organizationId, (tx) =>
      tx.select().from(apiKeys),
    );

    expect(rows).toEqual([]);
  });

  test("deleting a repository deletes its key", async () => {
    await runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx.delete(repositories).where(eq(repositories.id, seedA.repositoryIds[1] ?? "")),
    );

    const rows = await runWithinOrganization(database, seedA.organizationId, (tx) =>
      tx
        .select()
        .from(apiKeys)
        .where(eq(apiKeys.repositoryId, seedA.repositoryIds[1] ?? "")),
    );

    expect(rows).toEqual([]);
  });
});

describe("setup pull request record", () => {
  test("a repository starts with no setup pull request", async () => {
    const [repository] = await runWithinOrganization(database, seedB.organizationId, (tx) =>
      tx.select().from(repositories),
    );

    expect(repository?.setupPullRequestUrl).toBeNull();
  });
});
