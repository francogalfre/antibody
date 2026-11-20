import { createGitHubClient } from "@/lib/github/client";

import type { UserInstallation } from "@/lib/github/schema";

const PAGE_SIZE = 100;
const ADMIN_ROLE = "admin";
const USER_ACCOUNT_TYPE = "User";

export async function listUserInstallations(userAccessToken: string): Promise<UserInstallation[]> {
  const client = createGitHubClient(userAccessToken);

  const response = await client.request("GET /user/installations", { per_page: PAGE_SIZE });

  return response.data.installations.flatMap((installation) => {
    const account = installation.account;

    if (!account || !("login" in account)) {
      return [];
    }

    return [
      {
        installationId: installation.id,
        accountId: Number(account.id),
        accountLogin: account.login,
        accountType: account.type,
      },
    ];
  });
}

export async function isAccountAdministrator(
  userAccessToken: string,
  installation: UserInstallation,
  userLogin: string,
): Promise<boolean> {
  if (installation.accountType === USER_ACCOUNT_TYPE) {
    return installation.accountLogin.toLowerCase() === userLogin.toLowerCase();
  }

  const client = createGitHubClient(userAccessToken);

  const response = await client.request("GET /user/memberships/orgs/{org}", {
    org: installation.accountLogin,
  });

  return response.data.role === ADMIN_ROLE && response.data.state === "active";
}
