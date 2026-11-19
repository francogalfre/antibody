import { respondUnauthorized } from "@/api/respond";
import { authenticateAction } from "@/oidc/authenticate";
import { RejectedTokenError } from "@/oidc/verify";

import type { ActionsClaims } from "@/oidc/schema";

export type AuthenticationOutcome =
  | { isAuthenticated: true; claims: ActionsClaims }
  | { isAuthenticated: false; response: Response };

export async function authenticateRequest(request: Request): Promise<AuthenticationOutcome> {
  try {
    const claims = await authenticateAction(request);

    return { isAuthenticated: true, claims };
  } catch (error) {
    if (error instanceof RejectedTokenError) {
      return { isAuthenticated: false, response: respondUnauthorized(error.message) };
    }

    throw error;
  }
}
