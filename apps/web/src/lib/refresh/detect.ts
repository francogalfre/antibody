import { createGitHubClient } from "@/lib/github/client";
import { DIAGNOSIS_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";
import { isWorkflowOutdated } from "@/lib/refresh/outdated";
import { readWorkflowText } from "@/lib/refresh/read";

import type { AccessibleRepository } from "@/lib/github/schema";

export async function detectOutdatedWorkflow(repository: AccessibleRepository): Promise<boolean> {
  const token = await mintInstallationToken({
    installationId: repository.installationId,
    permissions: DIAGNOSIS_PERMISSIONS,
    repositoryName: repository.name,
  });

  const workflow = await readWorkflowText(createGitHubClient(token), {
    owner: repository.owner,
    repo: repository.name,
  });

  return workflow !== null && isWorkflowOutdated(workflow);
}
