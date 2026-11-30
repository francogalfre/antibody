import { beforeAll, describe, expect, test } from "bun:test";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { platformMetrics } from "@antibody/database/schema/metrics";
import { organizations } from "@antibody/database/schema/organizations";
import { repositories } from "@antibody/database/schema/repositories";
import { runFeedback } from "@antibody/database/schema/feedback";
import { runs } from "@antibody/database/schema/runs";

import { APPLICATION_ROLE, createMigratedDatabase } from "@antibody/database/tests/pglite/create";

const { client, database } = await createMigratedDatabase();

async function seedRun(
  githubAccountId: number,
): Promise<{ organizationId: string; runId: string }> {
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

  const [run] = await database
    .insert(runs)
    .values({
      organizationId,
      repositoryId: repository?.id ?? "",
      mode: "improvement",
      startedAt: new Date(),
      pullRequestNumber: 6,
      pullRequestUrl: "https://github.com/acme/widgets/pull/6",
    })
    .returning();

  return { organizationId, runId: run?.id ?? "" };
}

let organizationA: { organizationId: string; runId: string };
let organizationB: { organizationId: string; runId: string };

beforeAll(async () => {
  organizationA = await seedRun(11);
  organizationB = await seedRun(12);

  await runWithinOrganization(database, organizationA.organizationId, (tx) =>
    tx.insert(runFeedback).values({
      organizationId: organizationA.organizationId,
      runId: organizationA.runId,
      message: "The description is too long.",
    }),
  );

  await client.exec("RESET ROLE");
  await database.insert(platformMetrics).values({ name: "runs_opened", value: 3 });
  await client.exec(`SET ROLE ${APPLICATION_ROLE}`);
});

describe("run feedback and platform metrics", () => {
  test("an organization reads only its own feedback", async () => {
    const visible = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.select().from(runFeedback),
    );

    expect(visible.map((row) => row.message)).toEqual(["The description is too long."]);
  });

  test("another organization reads no feedback of that run", async () => {
    const visible = await runWithinOrganization(database, organizationB.organizationId, (tx) =>
      tx.select().from(runFeedback),
    );

    expect(visible).toEqual([]);
  });

  test("the application role reads no platform metrics", async () => {
    const visible = await database.select().from(platformMetrics);

    expect(visible).toEqual([]);
  });

  test("a run keeps the link of the pull request it opened", async () => {
    const [run] = await runWithinOrganization(database, organizationA.organizationId, (tx) =>
      tx.select().from(runs),
    );

    expect(run?.pullRequestUrl).toBe("https://github.com/acme/widgets/pull/6");
  });
});
