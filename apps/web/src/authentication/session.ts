import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { getAuthentication } from "@/authentication/server";

export async function readSession() {
  const requestHeaders = await headers();

  return getAuthentication().api.getSession({ headers: requestHeaders });
}

export async function requireSession() {
  const session = await readSession();

  if (!session) {
    redirect("/");
  }

  return session;
}

const GITHUB_PROVIDER_ID = "github";

export async function readGitHubAccessToken(): Promise<string> {
  const requestHeaders = await headers();
  const authentication = getAuthentication();

  const accounts = await authentication.api.listUserAccounts({ headers: requestHeaders });
  const githubAccount = accounts.find((account) => account.providerId === GITHUB_PROVIDER_ID);

  if (!githubAccount) {
    redirect("/");
  }

  const response = await authentication.api.getAccessToken({
    body: { accountId: githubAccount.id },
    headers: requestHeaders,
  });

  return response.accessToken;
}
