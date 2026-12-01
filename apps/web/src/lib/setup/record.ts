import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";

export async function recordSetupPullRequest(
  organizationId: string,
  owner: string,
  name: string,
  pullRequestUrl: string,
): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .update(repositories)
      .set({ setupPullRequestUrl: pullRequestUrl })
      .where(and(eq(repositories.owner, owner), eq(repositories.name, name)));
  });
}
