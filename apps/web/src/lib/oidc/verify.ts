import { jwtVerify } from "jose";

import {
  actionsClaimsSchema,
  ACTIONS_ISSUER,
  ALLOWED_SIGNING_ALGORITHMS,
  ANTIBODY_AUDIENCE,
} from "@/lib/oidc/schema";
import { isAntibodyWorkflow, isScheduledOrManualRun } from "@/lib/oidc/workflow";

import type { JWTVerifyGetKey } from "jose";

import type { ActionsClaims } from "@/lib/oidc/schema";

export class RejectedTokenError extends Error {}

export async function verifyActionsToken(
  token: string,
  keySet: JWTVerifyGetKey,
): Promise<ActionsClaims> {
  const verified = await jwtVerify(token, keySet, {
    issuer: ACTIONS_ISSUER,
    audience: ANTIBODY_AUDIENCE,
    algorithms: ALLOWED_SIGNING_ALGORITHMS,
  }).catch(() => {
    throw new RejectedTokenError("The token signature, issuer or audience is not valid.");
  });

  const claims = actionsClaimsSchema.safeParse(verified.payload);

  if (!claims.success) {
    throw new RejectedTokenError("The token does not carry the expected claims.");
  }

  if (!isAntibodyWorkflow(claims.data) || !isScheduledOrManualRun(claims.data)) {
    throw new RejectedTokenError("The token does not come from the Antibody workflow.");
  }

  return claims.data;
}
