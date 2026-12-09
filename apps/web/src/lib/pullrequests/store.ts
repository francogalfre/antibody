import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";
import { runInSequence } from "@/lib/database/sequence";

import type { PullRequestUpdate, StoredPullRequest } from "@/lib/pullrequests/schema";

export async function listStoredPullRequests(
  organizationId: string,
  owner: string,
  name: string,
): Promise<StoredPullRequest[]> {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction
      .select({
        id: pullRequests.id,
        number: pullRequests.number,
        state: pullRequests.state,
        syncedAt: pullRequests.syncedAt,
      })
      .from(pullRequests)
      .innerJoin(repositories, eq(repositories.id, pullRequests.repositoryId))
      .where(and(eq(repositories.owner, owner), eq(repositories.name, name))),
  );
}

export async function applyPullRequestUpdates(
  organizationId: string,
  updates: PullRequestUpdate[],
): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await runInSequence(updates, async ({ id, ...columns }) => {
      await transaction.update(pullRequests).set(columns).where(eq(pullRequests.id, id));
    });
  });
}
