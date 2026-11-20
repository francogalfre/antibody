import { z } from "zod";

import { diagnosisSchema } from "@antibody/contracts/diagnosis";

import type { DiagnosisOutcome } from "@/lib/diagnosis/schema";

export const UNAVAILABLE_MESSAGE =
  "The diagnosis service is not reachable right now. Nothing was changed. Try again in a few minutes.";
export const INVALID_MESSAGE =
  "The diagnosis service answered with a report this page cannot read. Nothing was changed.";

const diagnosisTextSchema = z
  .string()
  .transform((text, context) => {
    try {
      return JSON.parse(text);
    } catch {
      context.addIssue({ code: "custom", message: "The response is not JSON." });

      return z.NEVER;
    }
  })
  .pipe(diagnosisSchema);

export function parseDiagnosisResponse(responseText: string): DiagnosisOutcome {
  const parsed = diagnosisTextSchema.safeParse(responseText);

  if (!parsed.success) {
    return { kind: "invalid", message: INVALID_MESSAGE };
  }

  return { kind: "ready", diagnosis: parsed.data };
}
