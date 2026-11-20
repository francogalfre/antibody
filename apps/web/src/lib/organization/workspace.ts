import { cache } from "react";

import { readGitHubAccessToken, requireSession } from "@/lib/auth/session";
import { listUserInstallations } from "@/lib/github/installations";
import { listAccessibleRepositories } from "@/lib/github/repositories";
import { deriveOrganizationId } from "@/lib/organization/identifier";

import type { UserInstallation } from "@/lib/github/schema";
import type { OrganizationAccess, Workspace } from "@/lib/organization/schema";

async function loadOrganizationAccess(
  accessToken: string,
  installation: UserInstallation,
): Promise<OrganizationAccess> {
  return {
    organizationId: deriveOrganizationId(installation.accountId),
    installation,
    repositories: await listAccessibleRepositories(accessToken, installation),
  };
}

export const loadWorkspace = cache(async (): Promise<Workspace> => {
  const session = await requireSession();
  const accessToken = await readGitHubAccessToken();

  const installations = await listUserInstallations(accessToken);
  const organizations = await Promise.all(
    installations.map((installation) => loadOrganizationAccess(accessToken, installation)),
  );

  return {
    userId: session.user.id,
    userLogin: session.user.githubLogin,
    accessToken,
    organizations,
  };
});
