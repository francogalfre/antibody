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
    summary: z.string().max(4000),
    files: z
      .array(
        z
          .object({
            path: z.string().min(1).max(255),
            action: z.enum(["create", "replace", "delete"]),
            content: z.union([z.string().max(50000), z.null()]),
          })
          .strict(),
      )
      .min(1)
      .max(20),
    evidence_urls: z.array(z.string()).min(1).max(50),
  })
  .strict();

export type PatchSchema = z.infer<typeof patchSchema>;
