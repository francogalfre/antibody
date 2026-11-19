import { redirect } from "next/navigation";

import { readEnvironment } from "@/environment/read";
import { createGitHubClient } from "@/github/client";
import { findAccessibleRepository } from "@/github/access";
import { SETUP_PERMISSIONS } from "@/github/permissions";
import { mintInstallationToken } from "@/github/token";
import { OrganizationAccessError, requireAdministeredOrganization } from "@/organization/authorize";
import { saveSettings } from "@/settings/save";
import { buildPullRequestBody, SETUP_TITLE } from "@/setup/body";
import { buildSetupFiles } from "@/setup/files";
import { openSetupPullRequest } from "@/setup/pullrequest";
import { buildSetupRedirect } from "@/setup/redirect";
import { readTemplateSources } from "@/setup/source";

import type { AccessibleRepository } from "@/github/schema";
import type { SetupChoices, SetupFile } from "@/setup/schema";

const BOT_SUFFIX = "[bot]";

async function renderSetupFiles(choices: SetupChoices): Promise<SetupFile[]> {
  const environment = readEnvironment();

  return buildSetupFiles(choices, await readTemplateSources(), {
    actionReference: environment.ANTIBODY_ACTION_REFERENCE,
    apiUrl: new URL(environment.ANTIBODY_PUBLIC_URL).origin,
  });
}

async function openPullRequestFor(
  repository: AccessibleRepository,
  choices: SetupChoices,
  files: SetupFile[],
): Promise<string> {
  const token = await mintInstallationToken({
    installationId: repository.installationId,
    permissions: SETUP_PERMISSIONS,
    repositoryName: repository.name,
  });

  return openSetupPullRequest(createGitHubClient(token), {
    botLogin: `${readEnvironment().GITHUB_APP_SLUG}${BOT_SUFFIX}`,
    owner: repository.owner,
    name: repository.name,
    files,
    title: SETUP_TITLE,
    body: buildPullRequestBody(choices, files),
  });
}

export async function performSetup(choices: SetupChoices): Promise<never> {
  const organization = await requireAdministeredOrganization(choices.owner);

  const repository = findAccessibleRepository(
    organization.repositories,
    choices.owner,
    choices.name,
  );

  if (!repository) {
    throw new OrganizationAccessError(
      "This repository is not covered by the installation you can read.",
    );
  }

  await saveSettings(organization.organizationId, choices);

  const files = await renderSetupFiles(choices);

  const pullRequestUrl = await openPullRequestFor(repository, choices, files);

  redirect(buildSetupRedirect(repository.owner, repository.name, pullRequestUrl));
}
