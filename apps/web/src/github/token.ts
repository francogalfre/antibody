import { App } from "@octokit/app";

import { readEnvironment } from "@/environment/read";

import type { TokenPermissions, TokenRequest } from "@/github/schema";

function createApplication(): App {
  const environment = readEnvironment();

  return new App({
    appId: environment.GITHUB_APP_ID,
    privateKey: environment.GITHUB_APP_PRIVATE_KEY,
  });
}

export function buildTokenParameters(
  installationId: number,
  permissions: TokenPermissions,
  repositoryName?: string,
) {
  if (!repositoryName) {
    return { installation_id: installationId, permissions };
  }

  return { installation_id: installationId, permissions, repositories: [repositoryName] };
}

export async function mintInstallationToken(request: TokenRequest): Promise<string> {
  const parameters = buildTokenParameters(
    request.installationId,
    request.permissions,
    request.repositoryName,
  );

  const response = await createApplication().octokit.request(
    "POST /app/installations/{installation_id}/access_tokens",
    parameters,
  );

  return response.data.token;
}
