import { createGitHubClient } from "@/lib/github/client";
import { selectAccessibleRepositories } from "@/lib/github/access";
import { LISTING_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";

import type { AccessibleRepository, GitHubRepository, UserInstallation } from "@/lib/github/schema";

const PAGE_SIZE = 100;

type RepositoryPayload = {
  id: number | bigint;
  name: string;
  default_branch: string;
  owner: { login: string };
  permissions?: { pull?: boolean } | undefined;
};

function toGitHubRepository(payload: RepositoryPayload): GitHubRepository {
  return {
    id: Number(payload.id),
    owner: payload.owner.login,
    name: payload.name,
    defaultBranch: payload.default_branch,
    canRead: payload.permissions?.pull ?? true,
  };
}

async function listRepositoriesOfInstallation(installationId: number): Promise<GitHubRepository[]> {
  const client = createGitHubClient(
    await mintInstallationToken({ installationId, permissions: LISTING_PERMISSIONS }),
  );

  const response = await client.request("GET /installation/repositories", { per_page: PAGE_SIZE });

  return response.data.repositories.map(toGitHubRepository);
}

async function listRepositoriesOfUser(
  userAccessToken: string,
  installationId: number,
): Promise<GitHubRepository[]> {
  const client = createGitHubClient(userAccessToken);

  const response = await client.request("GET /user/installations/{installation_id}/repositories", {
    installation_id: installationId,
    per_page: PAGE_SIZE,
  });

  return response.data.repositories.map(toGitHubRepository);
}

export async function listAccessibleRepositories(
  userAccessToken: string,
  installation: UserInstallation,
): Promise<AccessibleRepository[]> {
  const installationRepositories = await listRepositoriesOfInstallation(
    installation.installationId,
  );
  const userRepositories = await listRepositoriesOfUser(
    userAccessToken,
    installation.installationId,
  );

  return selectAccessibleRepositories(
    installationRepositories,
    userRepositories,
    installation.installationId,
  );
}
