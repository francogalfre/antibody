import { z } from "zod";

export const harnessSchema = z
  .object({
    path: z.string(),
    kind: z.enum([
      "agents_instructions",
      "claude_instructions",
      "claude_rule",
      "skill",
      "cursor_rule",
      "copilot_instructions",
      "reviewer_configuration",
      "memory",
    ]),
    content: z.string(),
  })
  .strict();

export type HarnessSchema = z.infer<typeof harnessSchema>;
