import { z } from "zod";

export const reportSchema = z
  .object({
    repository: z.string().regex(new RegExp("^[\\w.-]+/[\\w.-]+$")),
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
    ),
    patches: z.array(
      z
        .object({
          group_fingerprint: z.string(),
          fix_kind: z
            .enum([
              "edit_rule",
              "add_scoped_rule",
              "install_skill",
              "write_skill",
              "tune_reviewer",
              "delete_rule",
            ])
            .describe("The kind of harness improvement a patch makes."),
          title: z.string().max(72),
          summary: z.string(),
          files: z
            .array(
              z
                .object({
                  path: z.string(),
                  action: z
                    .enum(["create", "replace", "delete"])
                    .describe("What a patch does to one file."),
                  content: z.union([z.string(), z.null()]),
                })
                .strict()
                .describe("One file change inside a patch."),
            )
            .min(1),
          evidence_urls: z.array(z.string()).min(1),
        })
        .strict()
        .describe("A proposed harness improvement for one group."),
    ),
    skipped_group_fingerprints: z.array(z.string()),
    cost_in_dollars: z.number().gte(0),
  })
  .strict()
  .describe("What one run found, proposed and spent.");
export type ReportSchema = z.infer<typeof reportSchema>;
