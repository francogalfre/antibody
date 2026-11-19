import { z } from "zod";

export const stateSchema = z
  .object({
    version: z.literal(1).default(1),
    cursor: z.union([z.string(), z.null()]).default(null),
    is_vaccinated: z.boolean().default(false),
    seen_groups: z
      .array(
        z
          .object({
            fingerprint: z.string(),
            first_seen_at: z.string().datetime({ offset: true }),
            last_seen_at: z.string().datetime({ offset: true }),
            pull_request_url: z.union([z.string(), z.null()]),
          })
          .strict(),
      )
      .default([]),
    remembered_findings: z
      .array(
        z
          .object({
            id: z.string(),
            source: z.enum(["coderabbit", "greptile", "copilot", "bot", "human", "ci"]),
            pull_request_number: z.number().int().gte(1),
            url: z.string(),
            problem: z.string(),
            severity: z.enum(["low", "medium", "high"]),
            created_at: z.string().datetime({ offset: true }),
          })
          .strict(),
      )
      .default([]),
    tracked_rules: z
      .array(
        z
          .object({
            path: z.string(),
            group_fingerprint: z.string(),
            created_at: z.string().datetime({ offset: true }),
            findings_before_count: z.number().int().gte(0),
            findings_after_count: z.union([z.number().int().gte(0), z.null()]),
            rung: z
              .union([
                z.enum([
                  "type_or_structure",
                  "lint_rule",
                  "verification",
                  "hook_or_ci",
                  "repository_skill",
                  "scoped_instruction",
                  "reviewer_configuration",
                  "delete",
                ]),
                z.null(),
              ])
              .default(null),
            pull_request_url: z.union([z.string(), z.null()]).default(null),
            branch_name: z.union([z.string(), z.null()]).default(null),
            merged_at: z.union([z.string().datetime({ offset: true }), z.null()]).default(null),
            finding_ids: z.array(z.string()).default([]),
            effect: z.enum(["pending", "effective", "ineffective"]).default("pending"),
          })
          .strict(),
      )
      .default([]),
  })
  .strict();

export type StateSchema = z.infer<typeof stateSchema>;
