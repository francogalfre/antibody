import { Button } from "@antibody/ui/button";
import { Pathway } from "@/app/(dashboard)/components/pathway";
import { listRepositoryRows } from "@/lib/dashboard/queries";
import { readEnvironment } from "@/lib/environment/read";
import { buildInstallUrl } from "@/lib/github/install";
import { loadWorkspace } from "@/lib/organization/workspace";
import { syncOrganization } from "@/lib/organization/sync";
import { RepositoryList } from "@/app/(dashboard)/repositories/components/list";

import type { OrganizationAccess } from "@/lib/organization/schema";

export const metadata = { title: "Repositories" };

async function renderOrganization(userId: string, access: OrganizationAccess) {
  await syncOrganization(userId, access);

  const rows = await listRepositoryRows(access.organizationId);

  return (
    <RepositoryList
      key={access.organizationId}
      accountLogin={access.installation.accountLogin}
      repositories={access.repositories}
      rows={rows}
    />
  );
}

export default async function RepositoriesPage() {
  const workspace = await loadWorkspace();
  const installUrl = buildInstallUrl(readEnvironment().GITHUB_APP_SLUG);

  const sections = await Promise.all(
    workspace.organizations.map((access) => renderOrganization(workspace.userId, access)),
  );

  return (
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Repositories</h1>
        <Button variant={sections.length === 0 ? "primary" : "secondary"} asChild>
          <a href={installUrl}>Install the GitHub App</a>
        </Button>
      </div>
      {sections.length === 0 ? (
        <Pathway message="No installation yet. Install the GitHub App on the repositories you want Antibody to read." />
      ) : (
        sections
      )}
    </main>
  );
}
