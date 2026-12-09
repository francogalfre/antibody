import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";
import { requireRow } from "@/lib/database/require";

import type { ReportTarget } from "@/lib/reports/store";
import type { RepositorySchedule } from "@/lib/schedule/schema";

export async function readRepositorySchedule(target: ReportTarget): Promise<RepositorySchedule> {
  const [row] = await runWithinOrganization(
    getDatabase(),
    target.organizationId,
    async (transaction) =>
      transaction
        .select({ kind: repositories.scheduleKind, weekday: repositories.scheduleWeekday })
        .from(repositories)
        .where(eq(repositories.id, target.repositoryId)),
  );

  return requireRow(row);
}
