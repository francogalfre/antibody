import { z } from "zod";

export const trialSchema = z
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
  .strict();

export type TrialSchema = z.infer<typeof trialSchema>;
