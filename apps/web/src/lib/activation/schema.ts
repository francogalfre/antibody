import { z } from "zod";

export const activationRequestSchema = z.object({
  owner: z.string().min(1),
  name: z.string().min(1),
  isActive: z.boolean(),
});

export type ActivationRequest = z.infer<typeof activationRequestSchema>;
