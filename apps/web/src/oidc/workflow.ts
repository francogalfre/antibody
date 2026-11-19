import { AGENT_ENVIRONMENT, ALLOWED_EVENT_NAMES, ANTIBODY_WORKFLOW_PATH } from "@/oidc/schema";

import type { ActionsClaims } from "@/oidc/schema";

export function isAntibodyWorkflow(claims: ActionsClaims): boolean {
  const expectedPrefix = `${claims.repository}/${ANTIBODY_WORKFLOW_PATH}@`;

  return claims.job_workflow_ref.startsWith(expectedPrefix);
}

export function isScheduledOrManualRun(claims: ActionsClaims): boolean {
  return ALLOWED_EVENT_NAMES.some((eventName) => eventName === claims.event_name);
}

export function isAgentJob(claims: ActionsClaims): boolean {
  return claims.environment === AGENT_ENVIRONMENT;
}
