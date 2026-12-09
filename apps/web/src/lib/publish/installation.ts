import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";
import { findInstalledRepository } from "@/lib/reports/repository";

import type { ActionsClaims } from "@/lib/oidc/schema";
import type { InstallationLookup } from "@/lib/publish/schema";

export async function findInstallation(claims: ActionsClaims): Promise<InstallationLookup | null> {
  const target = await findInstalledRepository(claims);

  if (!target) {
    return null;
  }

  const [installation] = await runWithinOrganization(
    getDatabase(),
    target.organizationId,
    async (transaction) =>
      transaction
        .select({ githubInstallationId: installations.githubInstallationId })
        .from(repositories)
        .innerJoin(installations, eq(installations.id, repositories.installationId))
        .where(eq(repositories.id, target.repositoryId)),
  );

  if (!installation) {
    return null;
  }

  return { installationId: installation.githubInstallationId, isActive: target.isActive };
}
