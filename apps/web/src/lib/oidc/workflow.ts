import {
  AGENT_ENVIRONMENT,
  ALLOWED_EVENT_NAMES,
  ANTIBODY_WORKFLOW_PATH,
  PUBLISH_ENVIRONMENT,
} from "@/lib/oidc/schema";

import type { ActionsClaims } from "@/lib/oidc/schema";

export function isAntibodyWorkflow(claims: ActionsClaims): boolean {
  const expectedPrefix = `${claims.repository}/${ANTIBODY_WORKFLOW_PATH}@`;

  return claims.job_workflow_ref.startsWith(expectedPrefix);
}

export function isPinnedToDefaultBranch(claims: ActionsClaims, defaultBranch: string): boolean {
  const expected = `${claims.repository}/${ANTIBODY_WORKFLOW_PATH}@refs/heads/${defaultBranch}`;

  return claims.job_workflow_ref === expected;
}

export function isScheduledOrManualRun(claims: ActionsClaims): boolean {
  return ALLOWED_EVENT_NAMES.some((eventName) => eventName === claims.event_name);
}

export function isPublishJob(claims: ActionsClaims): boolean {
  return claims.environment === PUBLISH_ENVIRONMENT;
}

export function isAgentJob(claims: ActionsClaims): boolean {
  return claims.environment === AGENT_ENVIRONMENT;
}
