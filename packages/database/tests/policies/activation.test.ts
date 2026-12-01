import { beforeAll, describe, expect, test } from "bun:test";
import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { organizations } from "@antibody/database/schema/organizations";
import { repositories } from "@antibody/database/schema/repositories";

import { APPLICATION_ROLE, createMigratedDatabase } from "@antibody/database/tests/pglite/create";

const { client, database } = await createMigratedDatabase();

async function seedRepository(githubAccountId: number): Promise<string> {
  const [organization] = await database
    .insert(organizations)
    .values({ githubAccountId, githubLogin: `organization-${githubAccountId}` })
    .returning();

  const organizationId = organization?.id ?? "";

  const [installation] = await database
    .insert(installations)
    .values({ organizationId, githubInstallationId: githubAccountId })
    .returning();

  await database.insert(repositories).values({
    organizationId,
    installationId: installation?.id ?? "",
    githubId: githubAccountId,
    owner: `owner-${githubAccountId}`,
    name: "repository",
  });

  return organizationId;
}

let organizationA = "";
let organizationB = "";

beforeAll(async () => {
  organizationA = await seedRepository(21);
  organizationB = await seedRepository(22);
  await client.exec(`SET ROLE ${APPLICATION_ROLE}`);
});

describe("repository activation and schedule", () => {
  test("a new repository is inactive with a weekly schedule on Monday", async () => {
    const [repository] = await runWithinOrganization(database, organizationA, (tx) =>
      tx.select().from(repositories),
    );

    expect(repository?.isActive).toBe(false);
    expect(repository?.scheduleKind).toBe("weekly");
    expect(repository?.scheduleWeekday).toBe(1);
  });

  test("an organization activates its own repository", async () => {
    await runWithinOrganization(database, organizationA, (tx) =>
      tx.update(repositories).set({ isActive: true }).where(eq(repositories.githubId, 21)),
    );

    const [repository] = await runWithinOrganization(database, organizationA, (tx) =>
      tx.select().from(repositories),
    );

    expect(repository?.isActive).toBe(true);
  });

  test("an organization cannot activate a repository of another organization", async () => {
    await runWithinOrganization(database, organizationA, (tx) =>
      tx.update(repositories).set({ isActive: true }).where(eq(repositories.githubId, 22)),
    );

    const [repository] = await runWithinOrganization(database, organizationB, (tx) =>
      tx.select().from(repositories),
    );

    expect(repository?.isActive).toBe(false);
  });

  test("an organization saves the schedule of its own repository", async () => {
    await runWithinOrganization(database, organizationB, (tx) =>
      tx
        .update(repositories)
        .set({ scheduleKind: "daily", scheduleWeekday: 3 })
        .where(eq(repositories.githubId, 22)),
    );

    const [repository] = await runWithinOrganization(database, organizationB, (tx) =>
      tx.select().from(repositories),
    );

    expect(repository?.scheduleKind).toBe("daily");
  });
});
