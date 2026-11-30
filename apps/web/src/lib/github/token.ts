import { App } from "@octokit/app";

import { readEnvironment } from "@/lib/environment/read";

import type { InstallationCredential, TokenPermissions, TokenRequest } from "@/lib/github/schema";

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

export async function mintInstallationCredential(
  request: TokenRequest,
): Promise<InstallationCredential> {
  const parameters = buildTokenParameters(
    request.installationId,
    request.permissions,
    request.repositoryName,
  );

  const response = await createApplication().octokit.request(
    "POST /app/installations/{installation_id}/access_tokens",
    parameters,
  );

  return { token: response.data.token, expiresAt: response.data.expires_at };
}

export async function mintInstallationToken(request: TokenRequest): Promise<string> {
  const credential = await mintInstallationCredential(request);

  return credential.token;
}
