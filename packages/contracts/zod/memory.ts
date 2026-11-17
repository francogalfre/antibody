import { z } from "zod";

export const memorySchema = z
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
  .strict();

export type MemorySchema = z.infer<typeof memorySchema>;
