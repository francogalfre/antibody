import { z } from "zod";

export const groupSchema = z
  .object({
    id: z.string(),
    fingerprint: z.string(),
    label: z.string(),
    findings: z
      .array(
        z
          .object({
            id: z.string(),
            source: z.enum(["coderabbit", "greptile", "copilot", "bot", "human", "ci"]),
            origin: z.enum(["review_thread", "review", "issue_comment", "check_annotation"]),
            repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
            pull_request_number: z.number().int().gte(1),
            author_login: z.string(),
            body: z.string(),
            path: z.union([z.string(), z.null()]),
            line: z.union([z.number().int().gte(1), z.null()]),
            url: z.string(),
            created_at: z.string().datetime({ offset: true }),
            interpretation: z
              .union([
                z
                  .object({
                    problem: z.string().min(1).max(200),
                    severity: z.enum(["low", "medium", "high"]),
                    suggested_layer: z.union([
                      z.enum([
                        "types_and_structure",
                        "lint_and_format",
                        "verification",
                        "hooks_and_ci",
                        "skills_and_commands",
                        "instructions",
                        "permissions_and_context",
                        "environment",
                        "reviewers",
                        "memory",
                      ]),
                      z.null(),
                    ]),
                  })
                  .strict(),
                z.null(),
              ])
              .default(null),
            is_agent_authored: z.boolean().default(false),
          })
          .strict(),
      )
      .min(1),
    pull_request_count: z.number().int().gte(1),
    affected_directories: z.array(z.string()).default([]),
    harness_coverage: z
      .array(
        z
          .object({
            path: z.string(),
            similarity: z.number().gte(0).lte(1),
            is_enforced: z.boolean(),
          })
          .strict(),
      )
      .default([]),
    failure_cause_hint: z
      .union([
        z.enum([
          "missing_convention",
          "ignored_instruction",
          "misplaced_instruction",
          "conflicting_instructions",
          "missing_verification",
          "needs_enforcement",
          "product_code",
          "undetermined",
        ]),
        z.null(),
      ])
      .default(null),
    failure_cause_reason: z.union([z.string(), z.null()]).default(null),
  })
  .strict();

export type GroupSchema = z.infer<typeof groupSchema>;
