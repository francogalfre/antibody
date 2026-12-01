import { desc } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { runs } from "@antibody/database/schema/runs";

import { getDatabase } from "@/lib/database/database";

const RUN_LIMIT = 500;

export async function listActivitySources(organizationId: string) {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    const runSummaries = await transaction
      .select({ repositoryId: runs.repositoryId, status: runs.status, startedAt: runs.startedAt })
      .from(runs)
      .orderBy(desc(runs.startedAt))
      .limit(RUN_LIMIT);

    const pullRequestSummaries = await transaction
      .select({ repositoryId: pullRequests.repositoryId, state: pullRequests.state })
      .from(pullRequests);

    return { runSummaries, pullRequestSummaries };
  });
}
