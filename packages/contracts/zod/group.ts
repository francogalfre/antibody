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
            repository: z.string().regex(new RegExp("^[\\w.-]+/[\\w.-]+$")),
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
  .strict();

export type GroupSchema = z.infer<typeof groupSchema>;
