import { z } from "zod";

export const ACTIONS_ISSUER = "https://token.actions.githubusercontent.com";
export const ACTIONS_JWKS_URL = "https://token.actions.githubusercontent.com/.well-known/jwks";
export const ANTIBODY_AUDIENCE = "antibody";
export const ANTIBODY_WORKFLOW_PATH = ".github/workflows/antibody.yml";
export const ALLOWED_EVENT_NAMES = ["schedule", "workflow_dispatch"] as const;
export const AGENT_ENVIRONMENT = "antibody-agent";
export const PUBLISH_ENVIRONMENT = "antibody-publish";
export const ALLOWED_SIGNING_ALGORITHMS = ["RS256"];
export const HOSTED_RUNNER_ENVIRONMENT = "github-hosted";

export const actionsClaimsSchema = z.object({
  repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
  repository_id: z.coerce.number().int().gte(1),
  repository_owner: z.string().min(1),
  repository_owner_id: z.coerce.number().int().gte(1),
  job_workflow_ref: z.string().min(1),
  event_name: z.string().min(1),
  runner_environment: z.literal(HOSTED_RUNNER_ENVIRONMENT),
  environment: z.string().min(1).optional(),
});

export type ActionsClaims = z.infer<typeof actionsClaimsSchema>;
