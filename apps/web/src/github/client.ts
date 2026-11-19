import { Octokit } from "@octokit/core";

export type GitHubClient = Octokit;

export function createGitHubClient(token: string): GitHubClient {
  return new Octokit({ auth: token });
}
