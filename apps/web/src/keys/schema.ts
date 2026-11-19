import { z } from "zod";

import { configurationSchema } from "@antibody/contracts/configuration";

export const MINIMUM_API_KEY_LENGTH = 16;
export const MAXIMUM_API_KEY_LENGTH = 512;

export const providerSchema = configurationSchema["shape"]["model_provider"].unwrap();

export const apiKeyFormSchema = z.object({
  owner: z.string().min(1),
  provider: providerSchema,
  apiKey: z.string().trim().min(MINIMUM_API_KEY_LENGTH).max(MAXIMUM_API_KEY_LENGTH),
});

export const apiKeyDeleteSchema = z.object({
  owner: z.string().min(1),
  provider: providerSchema,
});

export type ModelProvider = z.infer<typeof providerSchema>;

export type StoredKeySummary = {
  provider: ModelProvider;
  lastFour: string;
};
