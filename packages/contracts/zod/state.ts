import { z } from "zod";

export const stateSchema = z
  .object({
    version: z.literal(1).default(1),
    cursor: z.union([z.string(), z.null()]).default(null),
    seen_groups: z
      .array(
        z
          .object({
            fingerprint: z.string(),
            first_seen_at: z.string().datetime({ offset: true }),
            last_seen_at: z.string().datetime({ offset: true }),
            pull_request_url: z.union([z.string(), z.null()]),
          })
          .strict()
          .describe("A group Antibody has already handled."),
      )
      .default([]),
    tracked_rules: z
      .array(
        z
          .object({
            path: z.string(),
            group_fingerprint: z.string(),
            created_at: z.string().datetime({ offset: true }),
            findings_before_count: z.number().int().gte(0),
            findings_after_count: z.union([z.number().int().gte(0), z.null()]),
          })
          .strict()
          .describe("A rule Antibody added and keeps measuring."),
      )
      .default([]),
  })
  .strict()
  .describe("The whole state file.");
export type StateSchema = z.infer<typeof stateSchema>;
