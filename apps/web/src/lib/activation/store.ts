import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";

export async function updateRepositoryActivation(
  organizationId: string,
  owner: string,
  name: string,
  isActive: boolean,
): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .update(repositories)
      .set({ isActive })
      .where(and(eq(repositories.owner, owner), eq(repositories.name, name)));
  });
}
