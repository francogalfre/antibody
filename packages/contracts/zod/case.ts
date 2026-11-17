import { z } from "zod";

export const caseSchema = z
  .object({
    repository: z.string().regex(new RegExp("^[\\w.-]+/[\\w.-]+$")),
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
                source: z
                  .enum(["coderabbit", "greptile", "copilot", "bot", "human", "ci"])
                  .describe("Who produced a finding."),
                origin: z
                  .enum(["review_thread", "review", "issue_comment", "check_annotation"])
                  .describe("Where on GitHub a finding was read from."),
                repository: z.string().regex(new RegExp("^[\\w.-]+/[\\w.-]+$")),
                pull_request_number: z.number().int().gte(1),
                author_login: z.string(),
                body: z.string(),
                path: z.union([z.string(), z.null()]),
                line: z.union([z.number().int().gte(1), z.null()]),
                url: z.string(),
                created_at: z.string().datetime({ offset: true }),
              })
              .strict()
              .describe("One review comment or CI failure."),
          )
          .min(1),
        pull_request_count: z.number().int().gte(1),
      })
      .strict()
      .describe("Findings that describe the same recurring problem."),
    harness_files: z.array(
      z
        .object({
          path: z.string(),
          kind: z
            .enum([
              "agents_instructions",
              "claude_instructions",
              "claude_rule",
              "skill",
              "cursor_rule",
              "copilot_instructions",
              "reviewer_configuration",
              "memory",
            ])
            .describe("The role a harness file plays."),
          content: z.string(),
        })
        .strict()
        .describe("A harness file read from the repository."),
    ),
    memory: z
      .object({
        sections: z.array(
          z
            .object({
              name: z
                .enum([
                  "overview",
                  "stack",
                  "commands",
                  "conventions",
                  "decisions",
                  "rejected",
                  "questions",
                ])
                .describe("The fixed sections of the memory file."),
              lines: z.array(z.string()),
            })
            .strict()
            .describe("One named section and its lines."),
        ),
      })
      .strict()
      .describe("The whole memory file."),
  })
  .strict()
  .describe("Everything the agent needs to decide a fix for one group.");
export type CaseSchema = z.infer<typeof caseSchema>;
