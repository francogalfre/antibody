import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";

import type { RepositorySchedule } from "@/lib/schedule/schema";

export async function saveRepositorySchedule(
  organizationId: string,
  owner: string,
  name: string,
  schedule: RepositorySchedule,
): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .update(repositories)
      .set({ scheduleKind: schedule.kind, scheduleWeekday: schedule.weekday })
      .where(and(eq(repositories.owner, owner), eq(repositories.name, name)));
  });
}
