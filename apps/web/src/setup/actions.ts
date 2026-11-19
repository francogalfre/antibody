"use server";

import { redirect } from "next/navigation";

import { readEnvironment } from "@/environment/read";
import { findAccessibleRepository } from "@/github/access";
import { mintInstallationToken } from "@/github/token";
import { requireAdministeredOrganization } from "@/organization/authorize";
import { saveSettings } from "@/settings/save";
import { buildPullRequestBody, SETUP_TITLE } from "@/setup/body";
import { buildSetupFiles } from "@/setup/files";
import { parseSetupForm } from "@/setup/parse";
import { openSetupPullRequest } from "@/setup/pullrequest";
import { buildSetupRedirect } from "@/setup/redirect";
import { readTemplateSources } from "@/setup/source";

export async function submitSetup(form: FormData): Promise<void> {
  const choices = parseSetupForm(form);

  const organization = await requireAdministeredOrganization(choices.owner);

  const repository = findAccessibleRepository(
    organization.repositories,
    choices.owner,
    choices.name,
  );

  if (!repository) {
    throw new Error("This repository is not covered by the installation you can read.");
  }

  await saveSettings(organization.organizationId, choices);

  const files = buildSetupFiles(
    choices,
    await readTemplateSources(),
    readEnvironment().ANTIBODY_ACTION_REFERENCE,
  );

  const pullRequestUrl = await openSetupPullRequest({
    installationToken: await mintInstallationToken(repository.installationId),
    owner: repository.owner,
    name: repository.name,
    files,
    title: SETUP_TITLE,
    body: buildPullRequestBody(choices, files),
  });

  redirect(buildSetupRedirect(repository.owner, repository.name, pullRequestUrl));
}
