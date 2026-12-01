import { redirect } from "next/navigation";

import { readEnvironment } from "@/lib/environment/read";
import { createGitHubClient } from "@/lib/github/client";
import { findAccessibleRepository } from "@/lib/github/access";
import { SETUP_PERMISSIONS } from "@/lib/github/permissions";
import { mintInstallationToken } from "@/lib/github/token";
import {
  OrganizationAccessError,
  requireAdministeredOrganization,
} from "@/lib/organization/authorize";
import { saveRepositorySchedule } from "@/lib/schedule/store";
import { saveSettings } from "@/lib/settings/save";
import { buildPullRequestBody, SETUP_TITLE } from "@/lib/setup/body";
import { resolveApiUrl } from "@/lib/setup/deployment";
import { buildSetupFiles } from "@/lib/setup/files";
import { openSetupPullRequest } from "@/lib/setup/pullrequest";
import { buildSetupRedirect } from "@/lib/setup/redirect";
import { recordSetupPullRequest } from "@/lib/setup/record";
import { readTemplateSources } from "@/lib/setup/source";

import type { AccessibleRepository } from "@/lib/github/schema";
import type { SetupChoices, SetupFile } from "@/lib/setup/schema";

const BOT_SUFFIX = "[bot]";

async function renderSetupFiles(choices: SetupChoices): Promise<SetupFile[]> {
  const environment = readEnvironment();

  return buildSetupFiles(choices, await readTemplateSources(), {
    actionReference: environment.ANTIBODY_ACTION_REFERENCE,
    apiUrl: resolveApiUrl(environment.ANTIBODY_PUBLIC_URL),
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

  const files = await renderSetupFiles(choices);

  await saveSettings(organization.organizationId, choices);
  await saveRepositorySchedule(organization.organizationId, repository.owner, repository.name, {
    kind: choices.scheduleKind,
    weekday: choices.scheduleWeekday,
  });

  const pullRequestUrl = await openPullRequestFor(repository, choices, files);

  await recordSetupPullRequest(
    organization.organizationId,
    repository.owner,
    repository.name,
    pullRequestUrl,
  );

  redirect(buildSetupRedirect(repository.owner, repository.name, pullRequestUrl));
}
