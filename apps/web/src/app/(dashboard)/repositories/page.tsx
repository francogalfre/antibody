import { Button } from "@antibody/ui/button";
import { Empty } from "@antibody/ui/empty";

import { ProjectBrowser } from "@/app/(dashboard)/repositories/components/browser";
import { buildProjectCards } from "@/lib/dashboard/cards";
import { listRepositoryRows } from "@/lib/dashboard/queries";
import { readEnvironment } from "@/lib/environment/read";
import { buildInstallUrl } from "@/lib/github/install";
import { syncOrganization } from "@/lib/organization/sync";
import { loadWorkspace } from "@/lib/organization/workspace";

import type { OrganizationAccess } from "@/lib/organization/schema";

export const metadata = { title: "Projects" };

async function loadProjects(userId: string, access: OrganizationAccess) {
  await syncOrganization(userId, access);

  const rows = await listRepositoryRows(access.organizationId);

  return buildProjectCards(access.repositories, rows);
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
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Projects</h1>
        <Button variant={projects.length === 0 ? "primary" : "secondary"} asChild>
          <a href={installUrl}>Install the GitHub App</a>
        </Button>
      </div>
      {projects.length === 0 ? (
        <Empty message="No repository yet. Install the GitHub App on the repositories you want Antibody to read." />
      ) : (
        <ProjectBrowser projects={projects} owners={owners} />
      )}
    </main>
  );
}
