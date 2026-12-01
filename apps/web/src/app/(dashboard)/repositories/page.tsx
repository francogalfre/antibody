import { PlusSignIcon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";

import { PageContainer } from "@/app/(dashboard)/components/container";
import { Onboarding } from "@/app/(dashboard)/repositories/components/onboarding";
import { ProjectBrowser } from "@/app/(dashboard)/repositories/components/browser";
import { Summary } from "@/app/(dashboard)/repositories/components/summary";
import { listActivitySources } from "@/lib/dashboard/activity";
import { buildProjectCards, totalProjects } from "@/lib/dashboard/cards";
import { listRepositoryRows } from "@/lib/dashboard/queries";
import { readEnvironment } from "@/lib/environment/read";
import { buildInstallUrl } from "@/lib/github/install";
import { syncOrganization } from "@/lib/organization/sync";
import { listStoredKeys } from "@/lib/keys/store";
import { buildOnboardingSteps, isOnboardingComplete } from "@/lib/onboarding/steps";
import { loadWorkspace } from "@/lib/organization/workspace";

import type { Metadata } from "next";

import type { OrganizationAccess } from "@/lib/organization/schema";

export const metadata: Metadata = {
  title: "Projects",
  description:
    "Every repository Antibody can read. Turn Antibody on or off per repository and see its harness score, last run and open pull requests.",
};

async function loadProjects(userId: string, access: OrganizationAccess) {
  await syncOrganization(userId, access);

  const rows = await listRepositoryRows(access.organizationId);
  const sources = await listActivitySources(access.organizationId);

  const keys = await listStoredKeys(access.organizationId);

  return {
    cards: buildProjectCards(access.repositories, rows, sources),
    hasKey: keys.length > 0,
    hasRun: sources.runSummaries.length > 0,
  };
}

export default async function RepositoriesPage() {
  const workspace = await loadWorkspace();
  const installUrl = buildInstallUrl(readEnvironment().GITHUB_APP_SLUG);

  const projectGroups = await Promise.all(
    workspace.organizations.map((access) => loadProjects(workspace.userId, access)),
  );

  const projects = projectGroups.flatMap((group) => group.cards);
  const input = {
    hasRepositories: projects.length > 0,
    hasActiveRepository: projects.some((project) => project.isActive),
    hasKey: projectGroups.some((group) => group.hasKey),
    hasRun: projectGroups.some((group) => group.hasRun),
  };
  const focus = projects.find((project) => project.isActive) ?? projects[0];
  const repositoryPath = focus ? `/repositories/${focus.owner}/${focus.name}` : null;
  const owners = [...new Set(projects.map((project) => project.owner))].toSorted();

  return (
    <PageContainer>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-[28px] font-semibold tracking-[-0.02em] text-bone-bright">
            Projects
          </h1>
          {projects.length > 0 ? <Summary totals={totalProjects(projects)} /> : null}
        </div>
        {projects.length > 0 ? (
          <Button asChild>
            <a href={installUrl}>
              <PlusSignIcon aria-hidden="true" className="size-4" />
              Add repositories
            </a>
          </Button>
        ) : null}
      </div>
      {isOnboardingComplete(input) ? null : (
        <Onboarding
          steps={buildOnboardingSteps(input)}
          installUrl={installUrl}
          repositoryPath={repositoryPath}
        />
      )}
      {projects.length > 0 ? <ProjectBrowser projects={projects} owners={owners} /> : null}
    </PageContainer>
  );
}
