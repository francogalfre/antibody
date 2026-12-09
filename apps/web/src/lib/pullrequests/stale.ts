import type { StoredPullRequest } from "@/lib/pullrequests/schema";

export const STALE_AFTER_IN_MILLISECONDS = 5 * 60 * 1000;
export const SYNC_LIMIT = 30;

const OPEN_STATE = "open";

function isStale(pullRequest: StoredPullRequest, now: Date): boolean {
  if (pullRequest.syncedAt === null) {
    return true;
  }

  const isFresh = now.getTime() - pullRequest.syncedAt.getTime() < STALE_AFTER_IN_MILLISECONDS;

  return pullRequest.state === OPEN_STATE && !isFresh;
}

export function selectPullRequestsToSync(
  pullRequests: StoredPullRequest[],
  now: Date,
): StoredPullRequest[] {
  return pullRequests.filter((pullRequest) => isStale(pullRequest, now)).slice(0, SYNC_LIMIT);
}
