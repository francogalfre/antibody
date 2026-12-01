import Link from "next/link";

import { Button } from "@antibody/ui/button";

import { ActivationToggle } from "@/app/(dashboard)/components/activation";
import { Metrics } from "@/app/(dashboard)/repositories/[owner]/[name]/components/metrics";
import { Sections } from "@/app/(dashboard)/repositories/[owner]/[name]/components/sections";
import { loadDashboard } from "@/lib/dashboard/queries";
import { listStoredKeys } from "@/lib/keys/store";
import { requireRepositoryAccess } from "@/lib/organization/lookup";
import { loadRunDetails } from "@/lib/runs/store";
import type { RepositorySchedule } from "@/lib/schedule/schema";
import { readSetupPullRequestUrl } from "@/lib/setup/redirect";

const GITHUB_URL_PREFIX = "https://github.com/";

export default async function RepositoryPage(
  properties: PageProps<"/repositories/[owner]/[name]">,
) {
  const { owner, name } = await properties.params;
  const search = await properties.searchParams;

  const { organization, repository } = await requireRepositoryAccess(owner, name);
  const dashboard = await loadDashboard(
    organization.organizationId,
    repository.owner,
    repository.name,
  );

  const repositoryId = dashboard?.repository.id;
  const runDetails = repositoryId
    ? await loadRunDetails(organization.organizationId, repositoryId)
    : [];
  const storedKeys = await listStoredKeys(organization.organizationId);
  const schedule: RepositorySchedule = {
    kind: dashboard?.repository.scheduleKind ?? "weekly",
    weekday: dashboard?.repository.scheduleWeekday ?? 1,
  };

  const setupUrl = readSetupPullRequestUrl(search["setup"]);
  const problems = dashboard?.problems ?? [];
  const recurringCount = problems.filter((problem) => problem.status === "active").length;
  const resolvedCount = problems.filter((problem) => problem.status === "resolved").length;
  const repositoryUrl = `${GITHUB_URL_PREFIX}${repository.owner}/${repository.name}`;

  return (
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="font-mono text-3xl font-medium text-bone-bright">
          {repository.owner}/{repository.name}
        </h1>
        <div className="flex flex-wrap items-center gap-3">
          <ActivationToggle
            owner={repository.owner}
            name={repository.name}
            isActive={dashboard?.repository.isActive ?? false}
          />
          <Button asChild>
            <Link href={`/repositories/${repository.owner}/${repository.name}/diagnosis`}>
              Diagnosis
            </Link>
          </Button>
          <Button variant="primary" asChild>
            <Link href={`/repositories/${repository.owner}/${repository.name}/setup`}>
              Add Antibody
            </Link>
          </Button>
        </div>
      </div>
      {setupUrl ? (
        <p className="mt-6 text-bone">
          Setup pull request opened: <a href={setupUrl}>{setupUrl}</a>
        </p>
      ) : null}
      <Metrics
        recurringCount={recurringCount}
        resolvedCount={resolvedCount}
        runs={dashboard?.runs ?? []}
      />
      <Sections
        dashboard={dashboard}
        owner={repository.owner}
        name={repository.name}
        repositoryUrl={repositoryUrl}
        runDetails={runDetails}
        schedule={schedule}
        storedKeys={storedKeys}
      />
    </main>
  );
}
