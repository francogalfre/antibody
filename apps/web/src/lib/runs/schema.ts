export type RunSource = {
  id: string;
  mode: string;
  status: string;
  startedAt: Date;
  costInDollars: number;
  pullRequestNumber: number | null;
  pullRequestUrl: string | null;
};

export type PullRequestSource = {
  number: number;
  rung: string;
  riskTier: string;
  state: string;
  problemId: string | null;
};

export type ProblemSource = {
  id: string;
  label: string;
  status: string;
  findingsCount: number;
};

export type EvidenceSource = {
  problemId: string;
  commentUrl: string;
};

export type FeedbackSource = {
  runId: string;
  message: string;
  createdAt: Date;
};

export type RunSources = {
  runs: RunSource[];
  pullRequests: PullRequestSource[];
  problems: ProblemSource[];
  evidence: EvidenceSource[];
  feedback: FeedbackSource[];
};

export type RunChange = {
  rung: string;
  riskTier: string;
  state: string;
  problemLabel: string | null;
};

export type RunProblem = {
  label: string;
  findingsCount: number;
};

export type RunDetail = {
  id: string;
  mode: string;
  status: string;
  startedAt: Date;
  costInDollars: number;
  pullRequestNumber: number | null;
  pullRequestUrl: string | null;
  change: RunChange | null;
  consideredCommentUrls: string[];
  consideredFindingsCount: number;
  unaddressedProblems: RunProblem[];
  feedbackMessages: string[];
};
