import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { deriveOrganizationId } from "@/organization/identifier";
import { getDatabase } from "@/persistence/database";

import type { ActionsClaims } from "@/oidc/schema";
import type { ReportTarget } from "@/reports/store";

export async function findInstalledRepository(claims: ActionsClaims): Promise<ReportTarget | null> {
  const organizationId = deriveOrganizationId(claims.repository_owner_id);
  const [owner, name] = claims.repository.split("/");

  if (!owner || !name) {
    return null;
  }

  const [repository] = await runWithinOrganization(
    getDatabase(),
    organizationId,
    async (transaction) =>
      transaction
        .select({ id: repositories.id })
        .from(repositories)
        .where(and(eq(repositories.owner, owner), eq(repositories.name, name))),
  );

  return repository ? { organizationId, repositoryId: repository.id } : null;
}
