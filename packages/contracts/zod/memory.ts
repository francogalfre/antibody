import { z } from "zod";

export const memorySchema = z
  .object({
    sections: z.array(
      z
        .object({
          name: z
            .enum([
              "overview",
              "stack",
              "commands",
              "conventions",
              "decisions",
              "rejected",
              "questions",
            ])
            .describe("The fixed sections of the memory file."),
          lines: z.array(z.string()),
        })
        .strict()
        .describe("One named section and its lines."),
    ),
  })
  .strict()
  .describe("The whole memory file.");
export type MemorySchema = z.infer<typeof memorySchema>;
