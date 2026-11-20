import { moveSetupBranch, planSetupBranch, SETUP_BRANCH } from "@/lib/setup/branch";
import { createSetupCommit } from "@/lib/setup/commit";

import type { GitHubClient } from "@/lib/github/client";
import type { RepositoryTarget, SetupPullRequestRequest } from "@/lib/setup/schema";

async function readDefaultBranchHead(client: GitHubClient, target: RepositoryTarget) {
  const repository = await client.request("GET /repos/{owner}/{repo}", target);

  const reference = await client.request("GET /repos/{owner}/{repo}/git/ref/{ref}", {
    ...target,
    ref: `heads/${repository.data.default_branch}`,
  });

  return { branch: repository.data.default_branch, sha: reference.data.object.sha };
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

export async function openSetupPullRequest(
  client: GitHubClient,
  request: SetupPullRequestRequest,
): Promise<string> {
  const target = { owner: request.owner, repo: request.name };

  const head = await readDefaultBranchHead(client, target);

  const plan = await planSetupBranch(client, target, head.sha, request.botLogin);

  const commitSha = await createSetupCommit(client, target, plan.parentSha, request.files);

  await moveSetupBranch(client, target, plan, commitSha);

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
