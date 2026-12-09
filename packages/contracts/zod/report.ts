import { z } from "zod";

export const reportSchema = z
  .object({
    repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
    mode: z.enum(["initial_vaccine", "improvement", "upkeep"]),
    started_at: z.string().datetime({ offset: true }),
    finished_at: z.string().datetime({ offset: true }),
    findings_count: z.number().int().gte(0),
    audit: z
      .union([
        z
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
                    "qodo",
                    "sourcery",
                    "graphite",
                    "golangci_lint",
                    "staticcheck",
                    "go_vet",
                    "clippy",
                    "checkstyle",
                    "pmd",
                    "spotbugs",
                    "detekt",
                    "ktlint",
                    "rubocop",
                    "phpstan",
                    "psalm",
                    "php_cs_fixer",
                    "dotnet_analyzers",
                    "swiftlint",
                    "dart_analyzer",
                    "credo",
                    "shellcheck",
                    "tflint",
                    "sqlfluff",
                    "hadolint",
                    "semgrep",
                    "ast_grep",
                    "pre_commit",
                    "editorconfig",
                    "dependency_cruiser",
                    "import_linter",
                    "eslint_plugin_boundaries",
                    "nx",
                    "archunit",
                    "deptrac",
                    "packwerk",
                    "sorbet",
                    "cargo_deny",
                    "rustfmt",
                    "gofmt",
                    "black",
                    "isort",
                    "rspec",
                    "go_test",
                    "cargo_test",
                    "junit",
                    "phpunit",
                    "gemini_cli",
                    "windsurf",
                    "cline",
                    "kiro",
                    "zed",
                    "aider",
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
                    "boundary_checker",
                    "security_scanner",
                    "structural_search",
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
        z.null(),
      ])
      .default(null),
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
        .strict(),
    ),
    patches: z.array(
      z
        .object({
          mode: z.enum(["initial_vaccine", "improvement", "upkeep"]),
          group_fingerprint: z.union([z.string(), z.null()]),
          rung: z.enum([
            "type_or_structure",
            "lint_rule",
            "verification",
            "hook_or_ci",
            "repository_skill",
            "scoped_instruction",
            "reviewer_configuration",
            "delete",
          ]),
          failure_cause: z
            .enum([
              "missing_convention",
              "ignored_instruction",
              "misplaced_instruction",
              "conflicting_instructions",
              "missing_verification",
              "needs_enforcement",
              "product_code",
              "undetermined",
            ])
            .default("undetermined"),
          risk_tier: z.enum(["standard", "sensitive", "report_only", "never"]),
          title: z.string().max(72),
          summary: z.string().max(4000),
          reasoning: z.string().max(4000),
          agent_before: z.string().max(400).default(""),
          agent_after: z.string().max(400).default(""),
          files: z
            .array(
              z
                .object({
                  path: z.string().min(1).max(255),
                  action: z.enum(["create", "replace", "delete"]),
                  content: z.union([z.string().max(50000), z.null()]),
                  reason: z.string().min(1).max(4000),
                })
                .strict(),
            )
            .min(1)
            .max(20),
          evidence_urls: z.array(z.string()).max(50),
          audit_check_ids: z.array(z.string()).default([]),
          check_results: z
            .array(
              z
                .object({
                  command: z.string(),
                  is_passing: z.boolean(),
                  output_excerpt: z.string().max(4000),
                })
                .strict(),
            )
            .default([]),
          report_only_notes: z.array(z.string()).max(10).default([]),
        })
        .strict(),
    ),
    outcomes: z
      .array(
        z
          .object({
            group_fingerprint: z.union([z.string(), z.null()]),
            kind: z.enum([
              "patch_ready",
              "no_change_needed",
              "dropped",
              "budget_exceeded",
              "skipped_unchanged",
              "skipped_open_limit",
            ]),
            reasons: z.array(z.string()).default([]),
            pull_request_url: z.union([z.string(), z.null()]).default(null),
          })
          .strict(),
      )
      .default([]),
    trials: z
      .array(
        z
          .object({
            group_fingerprint: z.string(),
            agent: z.enum(["claude_code", "codex"]),
            task_pull_request_number: z.number().int().gte(1),
            runs_per_side: z.number().int().gte(1).default(3),
            repeated_without_patch_count: z.number().int().gte(0),
            repeated_with_patch_count: z.number().int().gte(0),
            undetermined_without_patch_count: z.number().int().gte(0).default(0),
            undetermined_with_patch_count: z.number().int().gte(0).default(0),
            verdicts: z.array(
              z
                .object({
                  is_problem_repeated: z.union([z.boolean(), z.null()]),
                  method: z.enum(["lint_rule", "test", "model", "undetermined"]),
                  explanation: z.string().max(1000),
                })
                .strict(),
            ),
          })
          .strict(),
      )
      .default([]),
    trial_notes: z.array(z.string()).default([]),
    measurements: z
      .array(
        z
          .object({
            path: z.string(),
            group_fingerprint: z.string(),
            effect: z.enum(["pending", "effective", "ineffective"]),
            findings_before_count: z.number().int().gte(0),
            findings_after_count: z.number().int().gte(0),
          })
          .strict(),
      )
      .default([]),
    skipped_group_fingerprints: z.array(z.string()),
    cost_in_dollars: z.number().gte(0),
  })
  .strict();

export type ReportSchema = z.infer<typeof reportSchema>;
