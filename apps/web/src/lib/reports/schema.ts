import type { ReportSchema } from "@antibody/contracts/report";

export type Report = ReportSchema;
export type ReportMode = Report["mode"];
export type Rung = Report["patches"][number]["rung"];
export type RiskTier = Report["patches"][number]["risk_tier"];
export type Effect = NonNullable<Report["measurements"]>[number]["effect"];

export type EvidenceDraft = {
  githubCommentId: string;
  commentUrl: string;
};

export type ProblemDraft = {
  fingerprint: string;
  label: string;
  status: "active" | "resolved";
  findingsCount: number;
  pullRequestCount: number;
  firstSeenAt: Date;
  lastSeenAt: Date;
  evidence: EvidenceDraft[];
};

export type RunDraft = {
  mode: ReportMode;
  startedAt: Date;
  finishedAt: Date;
  costInDollars: number;
};

export type PullRequestDraft = {
  problemFingerprint: string | null;
  number: number;
  url: string;
  title: string;
  mode: ReportMode;
  rung: Rung;
  riskTier: RiskTier;
};

export type MeasurementDraft = {
  problemFingerprint: string;
  effect: Effect;
  findingsBeforeCount: number;
  findingsAfterCount: number;
};

export type ReportDrafts = {
  run: RunDraft;
  problems: ProblemDraft[];
  pullRequests: PullRequestDraft[];
  measurements: MeasurementDraft[];
};
