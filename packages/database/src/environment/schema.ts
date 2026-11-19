import { z } from "zod";

export const ROOT_KEY_LENGTH_IN_BYTES = 32;

export const databaseEnvironmentSchema = z.object({
  DATABASE_URL: z.url(),
});

const localKeyWrapperEnvironmentSchema = z.object({
  KEY_WRAPPER: z.literal("local"),
  LOCAL_ROOT_KEY: z
    .string()
    .refine((encoded) => Buffer.from(encoded, "base64").length === ROOT_KEY_LENGTH_IN_BYTES, {
      message: "LOCAL_ROOT_KEY must be 32 bytes encoded as base64",
    }),
});

const awsKeyWrapperEnvironmentSchema = z.object({
  KEY_WRAPPER: z.literal("aws"),
  AWS_REGION: z.string().min(1),
  AWS_KMS_KEY_ID: z.string().min(1),
});

export const keyWrapperEnvironmentSchema = z.discriminatedUnion("KEY_WRAPPER", [
  localKeyWrapperEnvironmentSchema,
  awsKeyWrapperEnvironmentSchema,
]);

export type DatabaseEnvironment = z.infer<typeof databaseEnvironmentSchema>;
export type KeyWrapperEnvironment = z.infer<typeof keyWrapperEnvironmentSchema>;
