import { createRemoteJWKSet } from "jose";

import { ACTIONS_JWKS_URL } from "@/oidc/schema";
import { RejectedTokenError, verifyActionsToken } from "@/oidc/verify";

import type { ActionsClaims } from "@/oidc/schema";

const BEARER_PREFIX = "Bearer ";

const remoteKeySet = createRemoteJWKSet(new URL(ACTIONS_JWKS_URL));

export function readBearerToken(request: Request): string {
  const header = request.headers.get("authorization") ?? "";

  if (!header.startsWith(BEARER_PREFIX)) {
    throw new RejectedTokenError("The request carries no bearer token.");
  }

  return header.slice(BEARER_PREFIX.length);
}

export async function authenticateAction(request: Request): Promise<ActionsClaims> {
  return verifyActionsToken(readBearerToken(request), remoteKeySet);
}
