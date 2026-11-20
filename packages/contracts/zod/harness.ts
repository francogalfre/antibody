import { z } from "zod";

export const harnessSchema = z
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
  .strict();

export type HarnessSchema = z.infer<typeof harnessSchema>;
