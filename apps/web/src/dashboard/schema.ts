import type { problems } from "@antibody/database/schema/problems";
import type { runs } from "@antibody/database/schema/runs";
import type { StoredDetectedTools } from "@antibody/database/schema/repositories";

export type RepositoryRow = {
  id: string;
  owner: string;
  name: string;
  auditScore: number | null;
  detectedTools: StoredDetectedTools;
};

export type ProblemRow = typeof problems.$inferSelect;
export type RunRow = typeof runs.$inferSelect;

export type EvidenceRow = {
  problemId: string;
  commentUrl: string;
};

export type PullRequestRow = {
  id: string;
  number: number;
  url: string;
  rung: string;
  riskTier: string;
  state: string;
  problemId: string | null;
  effect: string | null;
  findingsBeforeCount: number | null;
  findingsAfterCount: number | null;
};

export type DashboardData = {
  repository: RepositoryRow;
  problems: ProblemRow[];
  evidence: EvidenceRow[];
  pullRequests: PullRequestRow[];
  runs: RunRow[];
};
