import { createGitHubClient } from "@/lib/github/client";
import { DIAGNOSIS_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";
import { planPullRequestUpdates } from "@/lib/pullrequests/plan";
import { createPullRequestReader } from "@/lib/pullrequests/read";
import { selectPullRequestsToSync } from "@/lib/pullrequests/stale";
import { applyPullRequestUpdates, listStoredPullRequests } from "@/lib/pullrequests/store";
import { createStandardLogger } from "@/lib/publish/logger";

import type { AccessibleRepository } from "@/lib/github/schema";

async function refreshFromGitHub(
  organizationId: string,
  repository: AccessibleRepository,
): Promise<void> {
  const stale = selectPullRequestsToSync(
    await listStoredPullRequests(organizationId, repository.owner, repository.name),
    new Date(),
  );

  if (stale.length === 0) {
    return;
  }

  const token = await mintInstallationToken({
    installationId: repository.installationId,
    permissions: DIAGNOSIS_PERMISSIONS,
    repositoryName: repository.name,
  });

  const reader = createPullRequestReader(
    createGitHubClient(token),
    repository.owner,
    repository.name,
  );

  await applyPullRequestUpdates(
    organizationId,
    await planPullRequestUpdates(reader, stale, new Date()),
  );
}

export async function syncPullRequests(
  organizationId: string,
  repository: AccessibleRepository,
): Promise<void> {
  try {
    await refreshFromGitHub(organizationId, repository);
  } catch (error) {
    createStandardLogger().info("pull_request_sync_failed", {
      repository: `${repository.owner}/${repository.name}`,
      reason: String(error),
    });
  }
}
