import { and, desc, eq, isNotNull } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { runFeedback } from "@antibody/database/schema/feedback";
import { repositories } from "@antibody/database/schema/repositories";
import { runs } from "@antibody/database/schema/runs";

import { getDatabase } from "@/lib/database/database";
import { FormFailureError } from "@/lib/forms/failure";

import type { PullRequestRunOption } from "@/lib/feedback/schema";

const PULL_REQUEST_RUN_LIMIT = 50;

export async function listPullRequestRuns(
  organizationId: string,
  owner: string,
  name: string,
): Promise<PullRequestRunOption[]> {
  const rows = await runWithinOrganization(getDatabase(), organizationId, (transaction) =>
    transaction
      .select({
        runId: runs.id,
        pullRequestNumber: runs.pullRequestNumber,
        pullRequestUrl: runs.pullRequestUrl,
        startedAt: runs.startedAt,
      })
      .from(runs)
      .innerJoin(repositories, eq(repositories.id, runs.repositoryId))
      .where(
        and(
          eq(repositories.owner, owner),
          eq(repositories.name, name),
          isNotNull(runs.pullRequestUrl),
        ),
      )
      .orderBy(desc(runs.startedAt))
      .limit(PULL_REQUEST_RUN_LIMIT),
  );

  return rows.flatMap((row) =>
    row.pullRequestNumber === null || row.pullRequestUrl === null
      ? []
      : [
          {
            runId: row.runId,
            pullRequestNumber: row.pullRequestNumber,
            pullRequestUrl: row.pullRequestUrl,
            startedAt: row.startedAt,
          },
        ],
  );
}

export async function insertFeedbackForRun(
  organizationId: string,
  owner: string,
  name: string,
  input: { runId: string; userId: string; message: string },
): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    const [run] = await transaction
      .select({ pullRequestUrl: runs.pullRequestUrl })
      .from(runs)
      .innerJoin(repositories, eq(repositories.id, runs.repositoryId))
      .where(
        and(eq(runs.id, input.runId), eq(repositories.owner, owner), eq(repositories.name, name)),
      );

    if (!run?.pullRequestUrl) {
      throw new FormFailureError("That pull request is not in this repository.");
    }

    await transaction.insert(runFeedback).values({
      organizationId,
      runId: input.runId,
      userId: input.userId,
      pullRequestUrl: run.pullRequestUrl,
      message: input.message,
    });
  });
}
