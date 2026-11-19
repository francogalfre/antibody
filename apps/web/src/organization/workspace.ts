import { cache } from "react";

import { readGitHubAccessToken, requireSession } from "@/authentication/session";
import { listUserInstallations } from "@/github/installations";
import { listAccessibleRepositories } from "@/github/repositories";
import { deriveOrganizationId } from "@/organization/identifier";

import type { UserInstallation } from "@/github/schema";
import type { OrganizationAccess, Workspace } from "@/organization/schema";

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
