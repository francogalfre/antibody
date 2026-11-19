import { z } from "zod";

export const auditSchema = z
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
  .strict();

export type AuditSchema = z.infer<typeof auditSchema>;
