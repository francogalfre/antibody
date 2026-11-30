import { z } from "zod";

import type { AuthenticationOutcome } from "@/lib/api/authenticate";
import type { InstallationCredential, TokenRequest } from "@/lib/github/schema";
import type { ActionsClaims } from "@/lib/oidc/schema";

export const publishBodySchema = z.object({
  repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
});

export type PublishLogFields = {
  repository: string;
  installationId?: number;
  expiresAt?: string;
};

export type PublishLogger = {
  info: (event: string, fields: PublishLogFields) => void;
};

export type PublishLimiter = {
  isAllowed: (repository: string) => boolean;
};

export type PublishDependencies = {
  authenticate: (request: Request) => Promise<AuthenticationOutcome>;
  findInstallationId: (claims: ActionsClaims) => Promise<number | null>;
  mintCredential: (request: TokenRequest) => Promise<InstallationCredential>;
  limiter: PublishLimiter;
  logger: PublishLogger;
};
