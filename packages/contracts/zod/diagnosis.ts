import { z } from "zod";

export const diagnosisSchema = z
  .object({
    audit: z
      .object({
        repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
        detected_tools: z.array(
          z
            .object({
              name: z.enum([
                "coderabbit",
                "greptile",
                "copilot",
                "cursor_bugbot",
                "eslint",
                "biome",
                "oxlint",
                "prettier",
                "ruff",
                "typescript",
                "pyright",
                "mypy",
                "pytest",
                "vitest",
                "jest",
                "lefthook",
                "husky",
                "github_actions",
                "claude_code",
                "codex",
                "cursor",
                "pi",
              ]),
              category: z.enum([
                "reviewer",
                "linter",
                "formatter",
                "type_checker",
                "test_runner",
                "git_hooks",
                "continuous_integration",
                "coding_agent",
              ]),
              evidence_path: z.string(),
            })
            .strict(),
        ),
        harness_paths: z.array(z.string()),
        checks: z.array(
          z
            .object({
              id: z.string(),
              layer: z.enum([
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
              title: z.string().max(120),
              is_passing: z.boolean(),
              detail: z.string().max(1000),
              evidence_paths: z.array(z.string()).default([]),
            })
            .strict(),
        ),
        score: z.number().int().gte(0).lte(100),
      })
      .strict(),
    top_problems: z
      .array(
        z
          .object({
            label: z.string(),
            group_fingerprint: z.string(),
            finding_count: z.number().int().gte(1),
            pull_request_count: z.number().int().gte(1),
            evidence_urls: z.array(z.string()).min(1),
          })
          .strict(),
      )
      .max(5),
    lookback_in_days: z.number().int().gte(1),
    generated_at: z.string().datetime({ offset: true }),
  })
  .strict();

export type DiagnosisSchema = z.infer<typeof diagnosisSchema>;
