import type { RepositoryActivity } from "@/lib/dashboard/schema";

type RunSummary = {
  repositoryId: string;
  status: string;
  startedAt: Date;
};

type PullRequestSummary = {
  repositoryId: string;
  state: string;
};

const OPEN_STATE = "open";

export function summarizeActivity(
  repositoryId: string,
  runSummaries: RunSummary[],
  pullRequestSummaries: PullRequestSummary[],
): RepositoryActivity {
  const [lastRun] = runSummaries
    .filter((run) => run.repositoryId === repositoryId)
    .toSorted((first, second) => second.startedAt.getTime() - first.startedAt.getTime());

  const ownPullRequests = pullRequestSummaries.filter(
    (pullRequest) => pullRequest.repositoryId === repositoryId,
  );

  return {
    lastRunStatus: lastRun?.status ?? null,
    lastRunAt: lastRun?.startedAt ?? null,
    openPullRequestCount: ownPullRequests.filter((pullRequest) => pullRequest.state === OPEN_STATE)
      .length,
    pullRequestCount: ownPullRequests.length,
  };
}
