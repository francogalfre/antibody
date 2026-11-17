import { z } from "zod";

export const configurationSchema = z
  .object({
    version: z.literal(1).default(1),
    lookback_in_days: z.number().int().gte(1).lte(365).default(90),
    minimum_pull_requests_per_group: z.number().int().gte(2).default(3),
    sources: z
      .array(
        z
          .enum(["coderabbit", "greptile", "copilot", "bot", "human", "ci"])
          .describe("Who produced a finding."),
      )
      .default(["coderabbit", "greptile", "copilot", "bot", "human", "ci"]),
    ignored_authors: z.array(z.string()).default([]),
    model_preset: z
      .enum(["economy", "balanced", "max"])
      .describe("How much to spend on model quality.")
      .default("balanced"),
    model_provider: z.string().default("anthropic"),
    budget_in_dollars_per_run: z.number().gt(0).lte(100).default(1),
    is_dry_run: z.boolean().default(true),
  })
  .strict()
  .describe("Settings a repository gives Antibody.");
export type ConfigurationSchema = z.infer<typeof configurationSchema>;
