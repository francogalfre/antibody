import { z } from "zod";

export const configurationSchema = z
  .object({
    version: z.literal(1).default(1),
    supported_agents: z
      .array(z.enum(["claude_code", "codex", "cursor", "pi", "copilot"]))
      .default(["claude_code"]),
    frequency_in_days: z.number().int().gte(1).lte(30).default(3),
    lookback_in_days: z.number().int().gte(1).lte(365).default(90),
    minimum_pull_requests_per_group: z.number().int().gte(2).default(3),
    groups_per_run: z.number().int().gte(1).default(1),
    maximum_open_pull_requests: z.number().int().gte(1).default(3),
    sources: z
      .array(z.enum(["coderabbit", "greptile", "copilot", "bot", "human", "ci"]))
      .default(["coderabbit", "greptile", "copilot", "bot", "human", "ci"]),
    ignored_authors: z.array(z.string()).default([]),
    model_preset: z.enum(["economy", "balanced", "max"]).default("economy"),
    model_provider: z.enum(["openrouter", "vercel_ai_gateway"]).default("openrouter"),
    budget_in_dollars_per_run: z.number().gte(0.05).lte(100).default(1),
    maximum_run_minutes: z.number().int().gte(1).lte(120).default(12),
    is_trial_enabled: z.boolean().default(false),
    trial_agent: z.enum(["claude_code", "codex"]).default("claude_code"),
    is_dry_run: z.boolean().default(true),
  })
  .strict();

export type ConfigurationSchema = z.infer<typeof configurationSchema>;
