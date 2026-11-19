import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";

import { accounts, authenticationUsers, sessions, verifications } from "@/authentication/tables";
import { readEnvironment } from "@/environment/read";
import { getDatabase } from "@/persistence/database";

function createAuthentication() {
  const environment = readEnvironment();

  return betterAuth({
    secret: environment.BETTER_AUTH_SECRET,
    baseURL: environment.BETTER_AUTH_URL,
    database: drizzleAdapter(getDatabase(), {
      provider: "pg",
      schema: {
        user: authenticationUsers,
        session: sessions,
        account: accounts,
        verification: verifications,
      },
    }),
    user: {
      additionalFields: {
        githubLogin: { type: "string", required: true, input: false },
      },
    },
    socialProviders: {
      github: {
        clientId: environment.GITHUB_CLIENT_ID,
        clientSecret: environment.GITHUB_CLIENT_SECRET,
        mapProfileToUser: (profile) => ({ githubLogin: profile.login }),
      },
    },
    plugins: [nextCookies()],
  });
}

type Authentication = ReturnType<typeof createAuthentication>;

let sharedAuthentication: Authentication | null = null;

export function getAuthentication(): Authentication {
  sharedAuthentication ??= createAuthentication();

  return sharedAuthentication;
}
