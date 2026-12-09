import type { problems } from "@antibody/database/schema/problems";
import type { runs } from "@antibody/database/schema/runs";
import type { ScheduleKind } from "@/lib/schedule/schema";
import type { StoredDetectedTools } from "@antibody/database/schema/repositories";

export type RepositoryRow = {
  id: string;
  owner: string;
  name: string;
  auditScore: number | null;
  detectedTools: StoredDetectedTools;
  isActive: boolean;
  setupPullRequestUrl: string | null;
  scheduleKind: ScheduleKind;
  scheduleWeekday: number;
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
  title: string | null;
  branch: string | null;
  mode: string | null;
  createdAt: Date;
  rung: string;
  riskTier: string;
  state: string;
  problemId: string | null;
  effect: string | null;
  findingsBeforeCount: number | null;
  findingsAfterCount: number | null;
};

export type RepositoryActivity = {
  lastRunStatus: string | null;
  lastRunAt: Date | null;
  openPullRequestCount: number;
  pullRequestCount: number;
};

export type ProjectCard = RepositoryActivity & {
  owner: string;
  name: string;
  defaultBranch: string;
  isAdded: boolean;
  isActive: boolean;
  auditScore: number | null;
  tools: string[];
};

export type DashboardData = {
  repository: RepositoryRow;
  problems: ProblemRow[];
  evidence: EvidenceRow[];
  pullRequests: PullRequestRow[];
  runs: RunRow[];
};
