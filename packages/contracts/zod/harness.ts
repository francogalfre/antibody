import { z } from "zod";

export const harnessSchema = z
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
  .describe("A harness file read from the repository.");
export type HarnessSchema = z.infer<typeof harnessSchema>;
