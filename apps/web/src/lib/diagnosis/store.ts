import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";

import type { Diagnosis } from "@/lib/diagnosis/schema";

export type DiagnosisTarget = {
  organizationId: string;
  owner: string;
  name: string;
};

export async function storeDiagnosis(target: DiagnosisTarget, diagnosis: Diagnosis): Promise<void> {
  await runWithinOrganization(getDatabase(), target.organizationId, async (transaction) => {
    await transaction
      .update(repositories)
      .set({ detectedTools: diagnosis.audit.detected_tools, auditScore: diagnosis.audit.score })
      .where(and(eq(repositories.owner, target.owner), eq(repositories.name, target.name)));
  });
}
