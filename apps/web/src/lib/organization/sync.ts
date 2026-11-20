import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { installations } from "@antibody/database/schema/installations";
import { memberships } from "@antibody/database/schema/memberships";
import { organizations } from "@antibody/database/schema/organizations";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";
import { requireRow } from "@/lib/database/require";
import { runInSequence } from "@/lib/database/sequence";

import type { OrganizationAccess } from "@/lib/organization/schema";
import type { Transaction } from "@/lib/database/transaction";

async function upsertOrganization(
  transaction: Transaction,
  access: OrganizationAccess,
): Promise<void> {
  const { installation, organizationId } = access;

  await transaction
    .insert(organizations)
    .values({
      id: organizationId,
      githubAccountId: installation.accountId,
      githubLogin: installation.accountLogin,
    })
    .onConflictDoUpdate({
      target: organizations.id,
      set: { githubLogin: installation.accountLogin },
    });
}

async function upsertInstallation(
  transaction: Transaction,
  access: OrganizationAccess,
): Promise<string> {
  const githubInstallationId = access.installation.installationId;

  await transaction
    .insert(installations)
    .values({ organizationId: access.organizationId, githubInstallationId })
    .onConflictDoNothing();

  const [installationRow] = await transaction
    .select({ id: installations.id })
    .from(installations)
    .where(eq(installations.githubInstallationId, githubInstallationId));

  return requireRow(installationRow).id;
}

async function upsertRepositories(
  transaction: Transaction,
  access: OrganizationAccess,
  installationId: string,
): Promise<void> {
  await runInSequence(access.repositories, async (repository) => {
    await transaction
      .insert(repositories)
      .values({
        organizationId: access.organizationId,
        installationId,
        githubId: repository.id,
        owner: repository.owner,
        name: repository.name,
        defaultBranch: repository.defaultBranch,
      })
      .onConflictDoUpdate({
        target: [repositories.organizationId, repositories.githubId],
        set: {
          owner: repository.owner,
          name: repository.name,
          defaultBranch: repository.defaultBranch,
        },
      });
  });
}

export async function syncOrganization(userId: string, access: OrganizationAccess): Promise<void> {
  await runWithinOrganization(getDatabase(), access.organizationId, async (transaction) => {
    await upsertOrganization(transaction, access);

    const installationId = await upsertInstallation(transaction, access);

    await transaction
      .insert(memberships)
      .values({ organizationId: access.organizationId, userId })
      .onConflictDoNothing();

    await upsertRepositories(transaction, access, installationId);
  });
}
