import { redirect } from "next/navigation";

import { readEnvironment } from "@/lib/environment/read";
import { FormFailureError } from "@/lib/forms/failure";
import { findAccessibleRepository } from "@/lib/github/access";
import { createGitHubClient } from "@/lib/github/client";
import { SETUP_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";
import {
  OrganizationAccessError,
  requireAdministeredOrganization,
} from "@/lib/organization/authorize";
import { REFRESH_BODY, REFRESH_TITLE } from "@/lib/refresh/body";
import { isWorkflowOutdated } from "@/lib/refresh/outdated";
import { readWorkflowText } from "@/lib/refresh/read";
import { readSetupDeployment } from "@/lib/setup/deployment";
import { buildWorkflowFile } from "@/lib/setup/files";
import { openSetupPullRequest } from "@/lib/setup/pullrequest";
import { buildSetupRedirect } from "@/lib/setup/redirect";
import { readTemplateSources } from "@/lib/setup/source";

const BOT_SUFFIX = "[bot]";
const CURRENT_MESSAGE = "The workflow in this repository is already up to date.";

export async function performWorkflowRefresh(owner: string, name: string): Promise<never> {
  const organization = await requireAdministeredOrganization(owner);

  const repository = findAccessibleRepository(organization.repositories, owner, name);

  if (!repository) {
    throw new OrganizationAccessError(
      "This repository is not covered by the installation you can read.",
    );
  }

  const token = await mintInstallationToken({
    installationId: repository.installationId,
    permissions: SETUP_PERMISSIONS,
    repositoryName: repository.name,
  });
  const client = createGitHubClient(token);

  const current = await readWorkflowText(client, {
    owner: repository.owner,
    repo: repository.name,
  });

  if (current !== null && !isWorkflowOutdated(current)) {
    throw new FormFailureError(CURRENT_MESSAGE);
  }

  const sources = await readTemplateSources();

  const pullRequestUrl = await openSetupPullRequest(client, {
    botLogin: `${readEnvironment().GITHUB_APP_SLUG}${BOT_SUFFIX}`,
    owner: repository.owner,
    name: repository.name,
    files: [buildWorkflowFile(sources.workflow, readSetupDeployment())],
    title: REFRESH_TITLE,
    body: REFRESH_BODY,
  });

  redirect(buildSetupRedirect(repository.owner, repository.name, pullRequestUrl));
}
