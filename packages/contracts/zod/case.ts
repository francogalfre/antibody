import { z } from "zod";

export const caseSchema = z
  .object({
    repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
    group: z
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
              })
              .strict(),
          )
          .min(1),
        pull_request_count: z.number().int().gte(1),
      })
      .strict(),
    harness_files: z.array(
      z
        .object({
          path: z.string(),
          kind: z.enum([
            "agents_instructions",
            "claude_instructions",
            "claude_rule",
            "gemini_instructions",
            "conventions_instructions",
            "skill",
            "cursor_rule",
            "windsurf_rule",
            "copilot_instructions",
            "reviewer_configuration",
            "memory",
          ]),
          content: z.string(),
        })
        .strict(),
    ),
    memory: z
      .object({
        sections: z.array(
          z
            .object({
              name: z.enum([
                "overview",
                "stack",
                "commands",
                "conventions",
                "decisions",
                "rejected",
                "questions",
              ]),
              lines: z.array(z.string()),
            })
            .strict(),
        ),
      })
      .strict(),
  })
  .strict();

export type CaseSchema = z.infer<typeof caseSchema>;
