import { FormFailureError } from "@/lib/forms/failure";

import type { GitHubClient } from "@/lib/github/client";
import type {
  BranchComparison,
  BranchRange,
  CommitOwners,
  BranchPlan,
  RepositoryTarget,
} from "@/lib/setup/schema";

export const SETUP_BRANCH = "antibody/setup";
const COMMITS_PER_PAGE = 100;

type CommitAccount = { login?: string } | null;

type CommitPayload = {
  author: CommitAccount;
  committer: CommitAccount;
};

export class SetupBranchConflictError extends FormFailureError {}

async function readSetupBranchHead(
  client: GitHubClient,
  target: RepositoryTarget,
): Promise<string | null> {
  const matching = await client.request("GET /repos/{owner}/{repo}/git/matching-refs/{ref}", {
    ...target,
    ref: `heads/${SETUP_BRANCH}`,
  });

  const exact = matching.data.find((reference) => reference.ref === `refs/heads/${SETUP_BRANCH}`);

  return exact?.object.sha ?? null;
}

function readLogin(account: CommitAccount): string | null {
  return account?.login ?? null;
}

function readCommitOwners(commit: CommitPayload): CommitOwners {
  return { authorLogin: readLogin(commit.author), committerLogin: readLogin(commit.committer) };
}

async function compareWithDefault(
  client: GitHubClient,
  target: RepositoryTarget,
  range: BranchRange,
): Promise<BranchComparison> {
  const comparison = await client.request("GET /repos/{owner}/{repo}/compare/{basehead}", {
    ...target,
    basehead: `${range.baseSha}...${range.headSha}`,
    per_page: COMMITS_PER_PAGE,
  });

  return {
    aheadBy: comparison.data.ahead_by,
    commits: comparison.data.commits.map(readCommitOwners),
  };
}

function isOwnedByBot(comparison: BranchComparison, botLogin: string): boolean {
  const isListComplete = comparison.aheadBy === comparison.commits.length;

  const isEveryCommitOwned = comparison.commits.every(
    (commit) => commit.authorLogin === botLogin && commit.committerLogin === botLogin,
  );

  return isListComplete && isEveryCommitOwned;
}

export async function planSetupBranch(
  client: GitHubClient,
  target: RepositoryTarget,
  defaultBranchSha: string,
  botLogin: string,
): Promise<BranchPlan> {
  const existingSha = await readSetupBranchHead(client, target);

  if (!existingSha) {
    return { parentSha: defaultBranchSha, existingSha: null };
  }

  const comparison = await compareWithDefault(client, target, {
    baseSha: defaultBranchSha,
    headSha: existingSha,
  });

  if (comparison.aheadBy === 0) {
    return { parentSha: defaultBranchSha, existingSha };
  }

  if (!isOwnedByBot(comparison, botLogin)) {
    throw new SetupBranchConflictError(
      `The branch ${SETUP_BRANCH} has commits that Antibody did not write. Delete or rename that branch and run the setup again.`,
    );
  }

  return { parentSha: existingSha, existingSha };
}

export async function moveSetupBranch(
  client: GitHubClient,
  target: RepositoryTarget,
  plan: BranchPlan,
  commitSha: string,
): Promise<void> {
  if (plan.existingSha) {
    await client.request("PATCH /repos/{owner}/{repo}/git/refs/{ref}", {
      ...target,
      ref: `heads/${SETUP_BRANCH}`,
      sha: commitSha,
      force: false,
    });

    return;
  }

  await client.request("POST /repos/{owner}/{repo}/git/refs", {
    ...target,
    ref: `refs/heads/${SETUP_BRANCH}`,
    sha: commitSha,
  });
}
