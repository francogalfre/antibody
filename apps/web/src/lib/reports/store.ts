import { desc, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { problemEvidence } from "@antibody/database/schema/evidence";
import { measurements } from "@antibody/database/schema/measurements";
import { problems } from "@antibody/database/schema/problems";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { runs } from "@antibody/database/schema/runs";

import { getDatabase } from "@/lib/database/database";
import { requireRow } from "@/lib/database/require";
import { runInSequence } from "@/lib/database/sequence";

import type { Transaction } from "@/lib/database/transaction";
import type {
  EvidenceDraft,
  MeasurementDraft,
  ProblemDraft,
  PullRequestDraft,
  ReportDrafts,
} from "@/lib/reports/schema";

export type ReportTarget = {
  organizationId: string;
  repositoryId: string;
  isActive: boolean;
};

type ProblemIdentifiers = Map<string, string>;

type ProblemColumns = Omit<ProblemDraft, "evidence">;

async function insertRun(
  transaction: Transaction,
  target: ReportTarget,
  drafts: ReportDrafts,
): Promise<string> {
  const [run] = await transaction
    .insert(runs)
    .values({ ...target, ...drafts.run, status: "succeeded" })
    .returning({ id: runs.id });

  return requireRow(run).id;
}

async function upsertProblemRow(
  transaction: Transaction,
  target: ReportTarget,
  columns: ProblemColumns,
): Promise<string> {
  const { firstSeenAt, ...updatable } = columns;

  const [problem] = await transaction
    .insert(problems)
    .values({ ...target, ...updatable, firstSeenAt })
    .onConflictDoUpdate({
      target: [problems.repositoryId, problems.fingerprint],
      set: updatable,
    })
    .returning({ id: problems.id });

  return requireRow(problem).id;
}

async function insertEvidence(
  transaction: Transaction,
  target: ReportTarget,
  problemId: string,
  evidence: EvidenceDraft[],
): Promise<void> {
  if (evidence.length === 0) {
    return;
  }

  const rows = evidence.map((entry) => ({
    organizationId: target.organizationId,
    problemId,
    githubCommentId: entry.githubCommentId,
    commentUrl: entry.commentUrl,
  }));

  await transaction.insert(problemEvidence).values(rows).onConflictDoNothing();
}

async function upsertProblem(
  transaction: Transaction,
  target: ReportTarget,
  draft: ProblemDraft,
): Promise<string> {
  const { evidence, ...columns } = draft;

  const problemId = await upsertProblemRow(transaction, target, columns);

  await insertEvidence(transaction, target, problemId, evidence);

  return problemId;
}

async function upsertProblems(
  transaction: Transaction,
  target: ReportTarget,
  drafts: ProblemDraft[],
): Promise<ProblemIdentifiers> {
  const identifiers: ProblemIdentifiers = new Map();

  await runInSequence(drafts, async (draft) => {
    identifiers.set(draft.fingerprint, await upsertProblem(transaction, target, draft));
  });

  return identifiers;
}

async function upsertPullRequests(
  transaction: Transaction,
  target: ReportTarget,
  drafts: PullRequestDraft[],
  identifiers: ProblemIdentifiers,
): Promise<void> {
  await runInSequence(drafts, async (draft) => {
    const problemId = draft.problemFingerprint
      ? (identifiers.get(draft.problemFingerprint) ?? null)
      : null;
    const columns = {
      problemId,
      url: draft.url,
      title: draft.title,
      mode: draft.mode,
      rung: draft.rung,
      riskTier: draft.riskTier,
    };

    await transaction
      .insert(pullRequests)
      .values({ ...target, number: draft.number, ...columns })
      .onConflictDoUpdate({
        target: [pullRequests.repositoryId, pullRequests.number],
        set: columns,
      });
  });
}

async function findLatestPullRequestId(
  transaction: Transaction,
  problemId: string,
): Promise<string | null> {
  const [latest] = await transaction
    .select({ id: pullRequests.id })
    .from(pullRequests)
    .where(eq(pullRequests.problemId, problemId))
    .orderBy(desc(pullRequests.createdAt))
    .limit(1);

  return latest?.id ?? null;
}

async function upsertMeasurement(
  transaction: Transaction,
  target: ReportTarget,
  draft: MeasurementDraft,
  identifiers: ProblemIdentifiers,
): Promise<void> {
  const problemId = identifiers.get(draft.problemFingerprint);
  const pullRequestId = problemId ? await findLatestPullRequestId(transaction, problemId) : null;

  if (!pullRequestId) {
    return;
  }

  const columns = {
    effect: draft.effect,
    findingsBeforeCount: draft.findingsBeforeCount,
    findingsAfterCount: draft.findingsAfterCount,
    measuredAt: new Date(),
  };

  await transaction
    .insert(measurements)
    .values({ organizationId: target.organizationId, pullRequestId, ...columns })
    .onConflictDoUpdate({ target: measurements.pullRequestId, set: columns });
}

export async function storeReport(target: ReportTarget, drafts: ReportDrafts): Promise<string> {
  return runWithinOrganization(getDatabase(), target.organizationId, async (transaction) => {
    const runId = await insertRun(transaction, target, drafts);

    const identifiers = await upsertProblems(transaction, target, drafts.problems);

    await upsertPullRequests(transaction, target, drafts.pullRequests, identifiers);

    await runInSequence(drafts.measurements, (measurement) =>
      upsertMeasurement(transaction, target, measurement, identifiers),
    );

    return runId;
  });
}
