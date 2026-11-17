import { z } from "zod";

export const findingSchema = z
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
  .describe("One review comment or CI failure.");
export type FindingSchema = z.infer<typeof findingSchema>;
