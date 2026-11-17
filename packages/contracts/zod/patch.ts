import { z } from "zod";

export const patchSchema = z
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
  .describe("A proposed harness improvement for one group.");
export type PatchSchema = z.infer<typeof patchSchema>;
