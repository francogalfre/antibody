import { z } from "zod";

export const reportSchema = z
  .object({
    repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
    started_at: z.string().datetime({ offset: true }),
    finished_at: z.string().datetime({ offset: true }),
    findings_count: z.number().int().gte(0),
    groups: z.array(
      z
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
    ),
    patches: z.array(
      z
        .object({
          group_fingerprint: z.string(),
          fix_kind: z.enum([
            "edit_rule",
            "add_scoped_rule",
            "install_skill",
            "write_skill",
            "tune_reviewer",
            "delete_rule",
          ]),
          title: z.string().max(72),
          summary: z.string().max(4000),
          files: z
            .array(
              z
                .object({
                  path: z.string().min(1).max(255),
                  action: z.enum(["create", "replace", "delete"]),
                  content: z.union([z.string().max(50000), z.null()]),
                })
                .strict(),
            )
            .min(1)
            .max(20),
          evidence_urls: z.array(z.string()).min(1).max(50),
        })
        .strict(),
    ),
    skipped_group_fingerprints: z.array(z.string()),
    cost_in_dollars: z.number().gte(0),
  })
  .strict();

export type ReportSchema = z.infer<typeof reportSchema>;
