import { z } from "zod";

const GITHUB_URL_PREFIX = "https://github.com/";

const pullRequestUrlSchema = z.url().startsWith(GITHUB_URL_PREFIX);

export function buildSetupRedirect(owner: string, name: string, pullRequestUrl: string): string {
  return `/repositories/${owner}/${name}?setup=${encodeURIComponent(pullRequestUrl)}`;
}

export function readSetupPullRequestUrl(candidate: string | string[] | undefined): string | null {
  const parsed = pullRequestUrlSchema.safeParse(candidate);

  return parsed.success ? parsed.data : null;
}
