import { z } from "zod";

export const ROOT_KEY_LENGTH_IN_BYTES = 32;

export const databaseEnvironmentSchema = z.object({
  DATABASE_URL: z.url(),
});

export const keyWrapperEnvironmentSchema = z.object({
  ANTIBODY_ROOT_KEY: z
    .string()
    .refine((encoded) => Buffer.from(encoded, "base64").length === ROOT_KEY_LENGTH_IN_BYTES, {
      message: "ANTIBODY_ROOT_KEY must be 32 bytes encoded as base64",
    }),
});

export type DatabaseEnvironment = z.infer<typeof databaseEnvironmentSchema>;
export type KeyWrapperEnvironment = z.infer<typeof keyWrapperEnvironmentSchema>;
