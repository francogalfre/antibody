import { z } from "zod";

import {
  databaseEnvironmentSchema,
  keyWrapperEnvironmentSchema,
} from "@antibody/database/environment/schema";

import { isSecureUrl } from "@/lib/environment/url";

export const MINIMUM_SECRET_LENGTH = 32;
export const ACTION_REFERENCE_PATTERN = /^[\w.-]+\/[\w.-]+(\/[\w.-]+)*@[0-9a-f]{40}$/;
const ESCAPED_NEWLINE = /\\n/g;

const secureUrlSchema = z
  .url()
  .refine((candidate) => isSecureUrl(candidate, process.env.NODE_ENV === "production"), {
    message: "The URL must use https (http://localhost is allowed outside production).",
  });

const applicationEnvironmentSchema = z.object({
  BETTER_AUTH_SECRET: z.string().min(MINIMUM_SECRET_LENGTH),
  BETTER_AUTH_URL: z.url(),
  ANTIBODY_PUBLIC_URL: secureUrlSchema,
  GITHUB_CLIENT_ID: z.string().min(1),
  GITHUB_CLIENT_SECRET: z.string().min(1),
  GITHUB_APP_ID: z.string().min(1),
  GITHUB_APP_PRIVATE_KEY: z
    .string()
    .min(1)
    .transform((privateKey) => privateKey.replace(ESCAPED_NEWLINE, "\n")),
  GITHUB_APP_SLUG: z.string().min(1),
  ANTIBODY_DIAGNOSIS_URL: secureUrlSchema,
  ANTIBODY_DIAGNOSIS_SECRET: z.string().min(MINIMUM_SECRET_LENGTH),
  ANTIBODY_ACTION_REFERENCE: z.string().regex(ACTION_REFERENCE_PATTERN),
});

export const environmentSchema = applicationEnvironmentSchema
  .and(databaseEnvironmentSchema)
  .and(keyWrapperEnvironmentSchema);

export type Environment = z.infer<typeof environmentSchema>;
