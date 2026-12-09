import { and, desc, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { problemEvidence } from "@antibody/database/schema/evidence";
import { measurements } from "@antibody/database/schema/measurements";
import { problems } from "@antibody/database/schema/problems";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { repositories } from "@antibody/database/schema/repositories";
import { runs } from "@antibody/database/schema/runs";

import { getDatabase } from "@/lib/database/database";

import type { Transaction } from "@/lib/database/transaction";
import type { DashboardData, RepositoryRow } from "@/lib/dashboard/schema";

const RUN_LIMIT = 20;
const EVIDENCE_LIMIT = 200;

async function selectRepository(
  transaction: Transaction,
  owner: string,
  name: string,
): Promise<RepositoryRow | null> {
  const [repository] = await transaction
    .select({
      id: repositories.id,
      owner: repositories.owner,
      name: repositories.name,
      auditScore: repositories.auditScore,
      detectedTools: repositories.detectedTools,
      isActive: repositories.isActive,
      setupPullRequestUrl: repositories.setupPullRequestUrl,
      scheduleKind: repositories.scheduleKind,
      scheduleWeekday: repositories.scheduleWeekday,
    })
    .from(repositories)
    .where(and(eq(repositories.owner, owner), eq(repositories.name, name)));

  return repository ?? null;
}

async function selectProblems(transaction: Transaction, repositoryId: string) {
  return transaction
    .select()
    .from(problems)
    .where(eq(problems.repositoryId, repositoryId))
    .orderBy(desc(problems.pullRequestCount));
}

async function selectEvidence(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      problemId: problemEvidence.problemId,
      commentUrl: problemEvidence.commentUrl,
    })
    .from(problemEvidence)
    .innerJoin(problems, eq(problems.id, problemEvidence.problemId))
    .where(eq(problems.repositoryId, repositoryId))
    .limit(EVIDENCE_LIMIT);
}

async function selectPullRequests(transaction: Transaction, repositoryId: string) {
  return transaction
    .select({
      id: pullRequests.id,
      number: pullRequests.number,
      url: pullRequests.url,
      title: pullRequests.title,
      branch: pullRequests.branch,
      mode: pullRequests.mode,
      createdAt: pullRequests.createdAt,
      rung: pullRequests.rung,
      riskTier: pullRequests.riskTier,
      state: pullRequests.state,
      problemId: pullRequests.problemId,
      effect: measurements.effect,
      findingsBeforeCount: measurements.findingsBeforeCount,
      findingsAfterCount: measurements.findingsAfterCount,
    })
    .from(pullRequests)
    .leftJoin(measurements, eq(measurements.pullRequestId, pullRequests.id))
    .where(eq(pullRequests.repositoryId, repositoryId))
    .orderBy(desc(pullRequests.createdAt));
}

async function selectRuns(transaction: Transaction, repositoryId: string) {
  return transaction
    .select()
    .from(runs)
    .where(eq(runs.repositoryId, repositoryId))
    .orderBy(desc(runs.startedAt))
    .limit(RUN_LIMIT);
}

export async function loadDashboard(
  organizationId: string,
  owner: string,
  name: string,
): Promise<DashboardData | null> {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    const repository = await selectRepository(transaction, owner, name);

    if (!repository) {
      return null;
    }

    return {
      repository,
      problems: await selectProblems(transaction, repository.id),
      evidence: await selectEvidence(transaction, repository.id),
      pullRequests: await selectPullRequests(transaction, repository.id),
      runs: await selectRuns(transaction, repository.id),
    };
  });
}

export async function listRepositoryRows(organizationId: string): Promise<RepositoryRow[]> {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction
      .select({
        id: repositories.id,
        owner: repositories.owner,
        name: repositories.name,
        auditScore: repositories.auditScore,
        detectedTools: repositories.detectedTools,
        isActive: repositories.isActive,
        setupPullRequestUrl: repositories.setupPullRequestUrl,
        scheduleKind: repositories.scheduleKind,
        scheduleWeekday: repositories.scheduleWeekday,
      })
      .from(repositories),
  );
}
