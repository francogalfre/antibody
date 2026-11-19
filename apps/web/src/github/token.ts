import { App } from "@octokit/app";

import { readEnvironment } from "@/environment/read";

function createApplication(): App {
  const environment = readEnvironment();

  return new App({
    appId: environment.GITHUB_APP_ID,
    privateKey: environment.GITHUB_APP_PRIVATE_KEY,
  });
}

export async function mintInstallationToken(installationId: number): Promise<string> {
  const response = await createApplication().octokit.request(
    "POST /app/installations/{installation_id}/access_tokens",
    { installation_id: installationId },
  );

  return response.data.token;
}
