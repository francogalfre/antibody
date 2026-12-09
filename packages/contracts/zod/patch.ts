import { z } from "zod";

export const patchSchema = z
  .object({
    mode: z.enum(["initial_vaccine", "improvement", "upkeep"]),
    group_fingerprint: z.union([z.string(), z.null()]),
    rung: z.enum([
      "type_or_structure",
      "lint_rule",
      "verification",
      "hook_or_ci",
      "repository_skill",
      "scoped_instruction",
      "reviewer_configuration",
      "delete",
    ]),
    failure_cause: z
      .enum([
        "missing_convention",
        "ignored_instruction",
        "misplaced_instruction",
        "conflicting_instructions",
        "missing_verification",
        "needs_enforcement",
        "product_code",
        "undetermined",
      ])
      .default("undetermined"),
    risk_tier: z.enum(["standard", "sensitive", "report_only", "never"]),
    title: z.string().max(72),
    summary: z.string().max(4000),
    reasoning: z.string().max(4000),
    agent_before: z.string().max(400).default(""),
    agent_after: z.string().max(400).default(""),
    files: z
      .array(
        z
          .object({
            path: z.string().min(1).max(255),
            action: z.enum(["create", "replace", "delete"]),
            content: z.union([z.string().max(50000), z.null()]),
            reason: z.string().min(1).max(4000),
          })
          .strict(),
      )
      .min(1)
      .max(20),
    evidence_urls: z.array(z.string()).max(50),
    audit_check_ids: z.array(z.string()).default([]),
    check_results: z
      .array(
        z
          .object({
            command: z.string(),
            is_passing: z.boolean(),
            output_excerpt: z.string().max(4000),
          })
          .strict(),
      )
      .default([]),
    report_only_notes: z.array(z.string()).max(10).default([]),
  })
  .strict();

export type PatchSchema = z.infer<typeof patchSchema>;
