import { PlusSignIcon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";
import { Empty } from "@antibody/ui/empty";

import { PageContainer } from "@/app/(dashboard)/components/container";
import { ProjectBrowser } from "@/app/(dashboard)/repositories/components/browser";
import { Summary } from "@/app/(dashboard)/repositories/components/summary";
import { listActivitySources } from "@/lib/dashboard/activity";
import { buildProjectCards, totalProjects } from "@/lib/dashboard/cards";
import { listRepositoryRows } from "@/lib/dashboard/queries";
import { readEnvironment } from "@/lib/environment/read";
import { buildInstallUrl } from "@/lib/github/install";
import { syncOrganization } from "@/lib/organization/sync";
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

  return buildProjectCards(access.repositories, rows, sources);
}

export default async function RepositoriesPage() {
  const workspace = await loadWorkspace();
  const installUrl = buildInstallUrl(readEnvironment().GITHUB_APP_SLUG);

  const projectGroups = await Promise.all(
    workspace.organizations.map((access) => loadProjects(workspace.userId, access)),
  );

  const projects = projectGroups.flat();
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
      {projects.length === 0 ? (
        <div className="mt-8">
          <Empty
            title="No repository connected yet"
            message="Install the Antibody GitHub App on the repositories you want it to read. It never writes to a repository without a pull request you review."
          >
            <Button variant="primary" asChild>
              <a href={installUrl}>
                <PlusSignIcon aria-hidden="true" className="size-4" />
                Install the GitHub App
              </a>
            </Button>
          </Empty>
        </div>
      ) : (
        <ProjectBrowser projects={projects} owners={owners} />
      )}
    </PageContainer>
  );
}
