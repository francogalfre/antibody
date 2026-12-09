import { z } from "zod";

export const caseSchema = z
  .object({
    repository: z.string().regex(/^[\w.-]+\/[\w.-]+$/),
    mode: z.enum(["initial_vaccine", "improvement", "upkeep"]),
    supported_agents: z.array(z.enum(["claude_code", "codex", "cursor", "pi", "copilot"])),
    group: z.union([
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
      z.null(),
    ]),
    audit: z.union([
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
    ]),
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
            "pi_instructions",
            "skill",
            "command",
            "subagent",
            "cursor_rule",
            "windsurf_rule",
            "copilot_instructions",
            "lint_configuration",
            "format_configuration",
            "type_configuration",
            "boundary_configuration",
            "check_script",
            "git_hook",
            "agent_hook",
            "ci_workflow",
            "agent_permissions",
            "mcp_configuration",
            "environment_setup",
            "reviewer_configuration",
            "pull_request_template",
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
