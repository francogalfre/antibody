import { z } from "zod";

export const patchSchema = z
  .object({
    group_fingerprint: z.string(),
    fix_kind: z.enum([
      "edit_rule",
      "add_scoped_rule",
      "install_skill",
      "write_skill",
      "tune_reviewer",
      "delete_rule",
    ]),
    title: z.string().max(72),
    summary: z.string(),
    files: z
      .array(
        z
          .object({
            path: z.string(),
            action: z.enum(["create", "replace", "delete"]),
            content: z.union([z.string(), z.null()]),
          })
          .strict(),
      )
      .min(1),
    evidence_urls: z.array(z.string()).min(1),
  })
  .strict();

export type PatchSchema = z.infer<typeof patchSchema>;
