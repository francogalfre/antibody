import type { GitHubClient } from "@/lib/github/client";
import type { PullRequestReader } from "@/lib/pullrequests/schema";

export function createPullRequestReader(
  client: GitHubClient,
  owner: string,
  repository: string,
): PullRequestReader {
  return async (number) => {
    const response = await client.request("GET /repos/{owner}/{repo}/pulls/{pull_number}", {
      owner,
      repo: repository,
      pull_number: number,
    });

    return response.data;
  };
}
