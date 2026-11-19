import { createGitHubClient } from "@/github/client";
import { selectAccessibleRepositories } from "@/github/access";
import { mintInstallationToken } from "@/github/token";

import type { AccessibleRepository, GitHubRepository, UserInstallation } from "@/github/schema";

const PAGE_SIZE = 100;

type RepositoryPayload = {
  id: number | bigint;
  name: string;
  owner: { login: string };
  permissions?: { pull?: boolean } | undefined;
};

function toGitHubRepository(payload: RepositoryPayload): GitHubRepository {
  return {
    id: Number(payload.id),
    owner: payload.owner.login,
    name: payload.name,
    canRead: payload.permissions?.pull ?? true,
  };
}

async function listRepositoriesOfInstallation(installationId: number): Promise<GitHubRepository[]> {
  const client = createGitHubClient(await mintInstallationToken(installationId));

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
