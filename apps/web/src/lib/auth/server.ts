import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";

import { accounts } from "@antibody/database/schema/accounts";
import { sessions } from "@antibody/database/schema/sessions";
import { users } from "@antibody/database/schema/users";
import { verifications } from "@antibody/database/schema/verifications";

import { readEnvironment } from "@/lib/environment/read";
import { getDatabase } from "@/lib/database/database";

import type { GithubProfile } from "better-auth/social-providers";

import type { Environment } from "@/lib/environment/schema";

function buildDatabaseAdapter() {
  return drizzleAdapter(getDatabase(), {
    provider: "pg",
    schema: {
      user: users,
      session: sessions,
      account: accounts,
      verification: verifications,
    },
  });
}

const GITHUB_NOREPLY_DOMAIN = "users.noreply.github.com";

function buildFallbackEmail(profile: GithubProfile): string {
  return `${profile.id}+${profile.login}@${GITHUB_NOREPLY_DOMAIN}`;
}

function mapGitHubProfile(profile: GithubProfile) {
  return { githubLogin: profile.login, email: profile.email ?? buildFallbackEmail(profile) };
}

async function preserveGitHubLogin<UserChanges extends { githubLogin?: string }>(
  user: UserChanges,
) {
  const { githubLogin: _ignoredLogin, ...allowedChanges } = user;

  return { data: allowedChanges };
}

function buildGitHubProvider(environment: Environment) {
  return {
    clientId: environment.GITHUB_CLIENT_ID,
    clientSecret: environment.GITHUB_CLIENT_SECRET,
    mapProfileToUser: mapGitHubProfile,
  };
}

function createAuthentication() {
  const environment = readEnvironment();

  return betterAuth({
    secret: environment.BETTER_AUTH_SECRET,
    baseURL: environment.BETTER_AUTH_URL,
    database: buildDatabaseAdapter(),
    user: {
      additionalFields: {
        githubLogin: { type: "string", required: true },
      },
    },
    account: { encryptOAuthTokens: true },
    socialProviders: { github: buildGitHubProvider(environment) },
    databaseHooks: { user: { update: { before: preserveGitHubLogin } } },
    plugins: [nextCookies()],
  });
}

type Authentication = ReturnType<typeof createAuthentication>;

let sharedAuthentication: Authentication | null = null;

export function getAuthentication(): Authentication {
  sharedAuthentication ??= createAuthentication();

  return sharedAuthentication;
}
