import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { isPinnedToDefaultBranch } from "@/lib/oidc/workflow";
import { deriveOrganizationId } from "@/lib/organization/identifier";
import { getDatabase } from "@/lib/database/database";

import type { ActionsClaims } from "@/lib/oidc/schema";
import type { ReportTarget } from "@/lib/reports/store";

export async function findInstalledRepository(claims: ActionsClaims): Promise<ReportTarget | null> {
  const organizationId = deriveOrganizationId(claims.repository_owner_id);

  const [repository] = await runWithinOrganization(
    getDatabase(),
    organizationId,
    async (transaction) =>
      transaction
        .select({
          id: repositories.id,
          defaultBranch: repositories.defaultBranch,
          isActive: repositories.isActive,
        })
        .from(repositories)
        .where(
          and(
            eq(repositories.organizationId, organizationId),
            eq(repositories.githubId, claims.repository_id),
          ),
        ),
  );

  if (!repository || !isPinnedToDefaultBranch(claims, repository.defaultBranch)) {
    return null;
  }

  return { organizationId, repositoryId: repository.id, isActive: repository.isActive };
}
