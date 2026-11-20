import { beforeAll, describe, expect, test } from "bun:test";
import { eq, sql } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { embeddings, EMBEDDING_DIMENSIONS } from "@antibody/database/schema/embeddings";
import { installations } from "@antibody/database/schema/installations";
import { organizations } from "@antibody/database/schema/organizations";
import { problems } from "@antibody/database/schema/problems";
import { repositories } from "@antibody/database/schema/repositories";
import { settings } from "@antibody/database/schema/settings";

import { APPLICATION_ROLE, createMigratedDatabase } from "@antibody/database/tests/pglite/create";

const TENANT_TABLES = [
  "organizations",
  "memberships",
  "installations",
  "repositories",
  "runs",
  "problems",
  "problem_evidence",
  "pull_requests",
  "measurements",
  "embeddings",
  "api_keys",
  "settings",
];

type Seeded = {
  organizationId: string;
  repositoryId: string;
  problemId: string;
};

const { client, database } = await createMigratedDatabase();

async function seedOrganization(githubAccountId: number): Promise<Seeded> {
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

  const repositoryId = repository?.id ?? "";

  const [problem] = await database
    .insert(problems)
    .values({
      organizationId,
      repositoryId,
      fingerprint: `fingerprint-${githubAccountId}`,
      label: "Missing return types",
      firstSeenAt: new Date(),
      lastSeenAt: new Date(),
    })
    .returning();

  const problemId = problem?.id ?? "";

  await database.insert(embeddings).values({
    organizationId,
    problemId,
    embedding: Array.from({ length: EMBEDDING_DIMENSIONS }, () => 0.1),
  });

  await database.insert(settings).values({ organizationId });

  return { organizationId, repositoryId, problemId };
}

let organizationA: Seeded;
let organizationB: Seeded;

beforeAll(async () => {
  organizationA = await seedOrganization(1);
  organizationB = await seedOrganization(2);

  await client.exec(`SET ROLE ${APPLICATION_ROLE}`);
});

describe("row level security by organization", () => {
  test("every tenant table has row level security enabled and forced", async () => {
    await client.exec("RESET ROLE");

    const rows = await client.query<{ relname: string }>(
      `SELECT relname FROM pg_class
       WHERE relname = ANY($1) AND relrowsecurity AND relforcerowsecurity`,
      [TENANT_TABLES],
    );

    await client.exec(`SET ROLE ${APPLICATION_ROLE}`);

    expect(rows.rows.length).toBe(TENANT_TABLES.length);
  });

  test("an organization reads only its own rows", async () => {
    const visible = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.select().from(repositories),
    );

    expect(visible.map((row) => row.id)).toEqual([organizationA.repositoryId]);
  });

  test("an organization reads only its own organization row", async () => {
    const visible = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.select().from(organizations),
    );

    expect(visible.map((row) => row.id)).toEqual([organizationA.organizationId]);
  });

  test("a query without an organization sees nothing", async () => {
    const visible = await database.select().from(problems);

    expect(visible).toEqual([]);
  });

  test("an organization cannot insert a row for another organization", async () => {
    const attempt = runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.insert(settings).values({ organizationId: organizationB.organizationId }),
    );

    await expect(attempt).rejects.toThrow();
  });

  test("an organization cannot update another organization's rows", async () => {
    const updated = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx
        .update(problems)
        .set({ label: "hijacked" })
        .where(eq(problems.id, organizationB.problemId))
        .returning(),
    );

    expect(updated).toEqual([]);
  });

  test("an organization cannot delete another organization's rows", async () => {
    const deleted = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.delete(repositories).where(eq(repositories.id, organizationB.repositoryId)).returning(),
    );

    expect(deleted).toEqual([]);
  });

  test("an organization cannot move a row to another organization", async () => {
    const attempt = runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx
        .update(settings)
        .set({ organizationId: organizationB.organizationId })
        .where(eq(settings.organizationId, organizationA.organizationId)),
    );

    await expect(attempt).rejects.toThrow();
  });

  test("the setting does not leak outside the transaction", async () => {
    await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.select().from(settings),
    );

    const leaked = await database.execute(
      sql`select current_setting('app.organization_id', true) as value`,
    );

    expect(leaked.rows[0]?.value ?? "").toBe("");
  });

  test("uninstalling an organization deletes every one of its rows", async () => {
    await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.delete(organizations).where(eq(organizations.id, organizationA.organizationId)),
    );

    const remaining = await runWithinOrganization(database, organizationB.organizationId, (tx) =>
      tx.select().from(embeddings),
    );

    await client.exec("RESET ROLE");
    const orphans = await database.select().from(embeddings);
    await client.exec(`SET ROLE ${APPLICATION_ROLE}`);

    expect(remaining.length).toBe(1);
    expect(orphans.length).toBe(1);
  });
});
