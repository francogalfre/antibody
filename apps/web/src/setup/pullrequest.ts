import { createGitHubClient } from "@/github/client";
import { runInSequence } from "@/persistence/sequence";

import type { GitHubClient } from "@/github/client";
import type { SetupFile, SetupPullRequestRequest } from "@/setup/schema";

export const SETUP_BRANCH = "antibody/setup";
const COMMIT_MESSAGE = "chore: add the antibody workflow and configuration";

type RepositoryTarget = {
  owner: string;
  repo: string;
};

async function readDefaultBranchHead(client: GitHubClient, target: RepositoryTarget) {
  const repository = await client.request("GET /repos/{owner}/{repo}", target);

  const reference = await client.request("GET /repos/{owner}/{repo}/git/ref/{ref}", {
    ...target,
    ref: `heads/${repository.data.default_branch}`,
  });

  return { branch: repository.data.default_branch, sha: reference.data.object.sha };
}

async function resetSetupBranch(
  client: GitHubClient,
  target: RepositoryTarget,
  sha: string,
): Promise<void> {
  const existing = await client.request("GET /repos/{owner}/{repo}/git/matching-refs/{ref}", {
    ...target,
    ref: `heads/${SETUP_BRANCH}`,
  });

  if (existing.data.length > 0) {
    await client.request("PATCH /repos/{owner}/{repo}/git/refs/{ref}", {
      ...target,
      ref: `heads/${SETUP_BRANCH}`,
      sha,
      force: true,
    });

    return;
  }

  await client.request("POST /repos/{owner}/{repo}/git/refs", {
    ...target,
    ref: `refs/heads/${SETUP_BRANCH}`,
    sha,
  });
}

async function writeFile(
  client: GitHubClient,
  target: RepositoryTarget,
  file: SetupFile,
): Promise<void> {
  await client.request("PUT /repos/{owner}/{repo}/contents/{path}", {
    ...target,
    path: file.path,
    branch: SETUP_BRANCH,
    message: COMMIT_MESSAGE,
    content: Buffer.from(file.content).toString("base64"),
  });
}

async function findOpenPullRequestUrl(
  client: GitHubClient,
  target: RepositoryTarget,
): Promise<string | null> {
  const open = await client.request("GET /repos/{owner}/{repo}/pulls", {
    ...target,
    head: `${target.owner}:${SETUP_BRANCH}`,
    state: "open",
  });

  return open.data[0]?.html_url ?? null;
}

export async function openSetupPullRequest(request: SetupPullRequestRequest): Promise<string> {
  const client = createGitHubClient(request.installationToken);
  const target = { owner: request.owner, repo: request.name };

  const head = await readDefaultBranchHead(client, target);

  await resetSetupBranch(client, target, head.sha);

  await runInSequence(request.files, (file) => writeFile(client, target, file));

  const existingUrl = await findOpenPullRequestUrl(client, target);

  if (existingUrl) {
    return existingUrl;
  }

  const created = await client.request("POST /repos/{owner}/{repo}/pulls", {
    ...target,
    head: SETUP_BRANCH,
    base: head.branch,
    title: request.title,
    body: request.body,
  });

  return created.data.html_url;
}
