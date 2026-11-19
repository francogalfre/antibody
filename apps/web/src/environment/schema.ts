import { z } from "zod";

import {
  databaseEnvironmentSchema,
  keyWrapperEnvironmentSchema,
} from "@antibody/database/environment/schema";

export const MINIMUM_SECRET_LENGTH = 32;
const ESCAPED_NEWLINE = /\\n/g;

const applicationEnvironmentSchema = z.object({
  BETTER_AUTH_SECRET: z.string().min(MINIMUM_SECRET_LENGTH),
  BETTER_AUTH_URL: z.url(),
  GITHUB_CLIENT_ID: z.string().min(1),
  GITHUB_CLIENT_SECRET: z.string().min(1),
  GITHUB_APP_ID: z.string().min(1),
  GITHUB_APP_PRIVATE_KEY: z
    .string()
    .min(1)
    .transform((privateKey) => privateKey.replace(ESCAPED_NEWLINE, "\n")),
  GITHUB_APP_SLUG: z.string().min(1),
  ANTIBODY_DIAGNOSIS_URL: z.url(),
  ANTIBODY_ACTION_REFERENCE: z.string().min(1),
});

export const environmentSchema = applicationEnvironmentSchema
  .and(databaseEnvironmentSchema)
  .and(keyWrapperEnvironmentSchema);

export type Environment = z.infer<typeof environmentSchema>;
