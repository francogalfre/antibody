import { desc, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { problemEvidence } from "@antibody/database/schema/evidence";
import { runFeedback } from "@antibody/database/schema/feedback";
import { problems } from "@antibody/database/schema/problems";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { runs } from "@antibody/database/schema/runs";

import { getDatabase } from "@/lib/database/database";
import { assembleRunDetails } from "@/lib/runs/assemble";

import type { Transaction } from "@/lib/database/transaction";
import type { RunDetail } from "@/lib/runs/schema";

const RUN_LIMIT = 50;
const EVIDENCE_LIMIT = 500;

async function selectRuns(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      id: runs.id,
      mode: runs.mode,
      status: runs.status,
      startedAt: runs.startedAt,
      costInDollars: runs.costInDollars,
      pullRequestNumber: runs.pullRequestNumber,
      pullRequestUrl: runs.pullRequestUrl,
    })
    .from(runs)
    .where(eq(runs.repositoryId, repositoryId))
    .orderBy(desc(runs.startedAt))
    .limit(RUN_LIMIT);
}

async function selectPullRequests(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      number: pullRequests.number,
      rung: pullRequests.rung,
      riskTier: pullRequests.riskTier,
      state: pullRequests.state,
      problemId: pullRequests.problemId,
    })
    .from(pullRequests)
    .where(eq(pullRequests.repositoryId, repositoryId));
}

async function selectProblems(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      id: problems.id,
      label: problems.label,
      status: problems.status,
      findingsCount: problems.findingsCount,
    })
    .from(problems)
    .where(eq(problems.repositoryId, repositoryId));
}

async function selectEvidence(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({ problemId: problemEvidence.problemId, commentUrl: problemEvidence.commentUrl })
    .from(problemEvidence)
    .innerJoin(problems, eq(problems.id, problemEvidence.problemId))
    .where(eq(problems.repositoryId, repositoryId))
    .limit(EVIDENCE_LIMIT);
}

async function selectFeedback(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      runId: runFeedback.runId,
      message: runFeedback.message,
      createdAt: runFeedback.createdAt,
    })
    .from(runFeedback)
    .innerJoin(runs, eq(runs.id, runFeedback.runId))
    .where(eq(runs.repositoryId, repositoryId))
    .orderBy(desc(runFeedback.createdAt));
}

export async function loadRunDetails(
  organizationId: string,
  repositoryId: string,
): Promise<RunDetail[]> {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    assembleRunDetails({
      runs: await selectRuns(transaction, repositoryId),
      pullRequests: await selectPullRequests(transaction, repositoryId),
      problems: await selectProblems(transaction, repositoryId),
      evidence: await selectEvidence(transaction, repositoryId),
      feedback: await selectFeedback(transaction, repositoryId),
    }),
  );
}
