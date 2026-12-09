import type { GitHubPullRequestPayload, PullRequestState } from "@/lib/pullrequests/schema";

const CLOSED_STATE = "closed";

export function readPullRequestState(payload: GitHubPullRequestPayload): PullRequestState {
  if (payload.merged_at !== null) {
    return "merged";
  }

  return payload.state === CLOSED_STATE ? "closed" : "open";
}
