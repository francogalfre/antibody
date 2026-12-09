import { readPullRequestState } from "@/lib/pullrequests/state";

import type {
  PullRequestReader,
  PullRequestUpdate,
  StoredPullRequest,
} from "@/lib/pullrequests/schema";

function toDate(timestamp: string | null): Date | null {
  return timestamp === null ? null : new Date(timestamp);
}

export async function planPullRequestUpdates(
  reader: PullRequestReader,
  pullRequests: StoredPullRequest[],
  now: Date,
): Promise<PullRequestUpdate[]> {
  const payloads = await Promise.all(pullRequests.map((pullRequest) => reader(pullRequest.number)));

  return pullRequests.flatMap((pullRequest, index) => {
    const payload = payloads[index];

    if (!payload) {
      return [];
    }

    return [
      {
        id: pullRequest.id,
        title: payload.title,
        branch: payload.head.ref,
        state: readPullRequestState(payload),
        mergedAt: toDate(payload.merged_at),
        closedAt: toDate(payload.closed_at),
        syncedAt: now,
      },
    ];
  });
}
