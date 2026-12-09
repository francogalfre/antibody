export type PullRequestState = "open" | "merged" | "closed";

export type GitHubPullRequestPayload = {
  title: string;
  state: string;
  merged_at: string | null;
  closed_at: string | null;
  head: { ref: string };
};

export type PullRequestReader = (number: number) => Promise<GitHubPullRequestPayload>;

export type StoredPullRequest = {
  id: string;
  number: number;
  state: string;
  syncedAt: Date | null;
};

export type PullRequestUpdate = {
  id: string;
  title: string;
  branch: string;
  state: PullRequestState;
  mergedAt: Date | null;
  closedAt: Date | null;
  syncedAt: Date;
};
