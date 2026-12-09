import { CheckmarkCircle02Icon } from "hugeicons-react";

import { PageContainer } from "@/app/(dashboard)/components/container";
import { RepositoryHeader } from "@/app/(dashboard)/repositories/[owner]/[name]/components/header";
import { Metrics } from "@/app/(dashboard)/repositories/[owner]/[name]/components/metrics";
import { RefreshForm } from "@/app/(dashboard)/repositories/[owner]/[name]/components/refresh";
import { Sections } from "@/app/(dashboard)/repositories/[owner]/[name]/components/sections";
import { loadDashboard } from "@/lib/dashboard/queries";
import { listStoredKeys } from "@/lib/keys/store";
import { requireRepositoryAccess } from "@/lib/organization/lookup";
import { syncPullRequests } from "@/lib/pullrequests/sync";
import { detectOutdatedWorkflow } from "@/lib/refresh/detect";
import { loadRunDetails } from "@/lib/runs/store";
import { readSetupPullRequestUrl } from "@/lib/setup/redirect";

import type { Metadata } from "next";

import type { RepositorySchedule } from "@/lib/schedule/schema";

const GITHUB_URL_PREFIX = "https://github.com/";

export async function generateMetadata(
  properties: PageProps<"/repositories/[owner]/[name]">,
): Promise<Metadata> {
  const { owner, name } = await properties.params;
  const fullName = `${owner}/${name}`;

  return {
    title: fullName,
    description: `Runs, recurring review problems, schedule and estimated cost of Antibody on ${fullName}.`,
    openGraph: { title: `${fullName} | Antibody`, url: `/repositories/${owner}/${name}` },
    twitter: { title: `${fullName} | Antibody` },
  };
}

export default async function RepositoryPage(
  properties: PageProps<"/repositories/[owner]/[name]">,
) {
  const { owner, name } = await properties.params;
  const search = await properties.searchParams;

  const { organization, repository } = await requireRepositoryAccess(owner, name);
  await syncPullRequests(organization.organizationId, repository);

  const dashboard = await loadDashboard(
    organization.organizationId,
    repository.owner,
    repository.name,
  );

  const repositoryId = dashboard?.repository.id;
  const runDetails = repositoryId
    ? await loadRunDetails(organization.organizationId, repositoryId)
    : [];
  const storedKeys = await listStoredKeys(organization.organizationId, repositoryId ?? null);
  const schedule: RepositorySchedule = {
    kind: dashboard?.repository.scheduleKind ?? "weekly",
    weekday: dashboard?.repository.scheduleWeekday ?? 1,
  };

  const isActive = dashboard?.repository.isActive ?? false;
  const isAdded = (dashboard?.repository.setupPullRequestUrl ?? null) !== null;
  const isOutdated = isAdded ? await detectOutdatedWorkflow(repository) : false;
  const initialTab = search["tab"] === "settings" ? "settings" : "runs";

  const setupUrl = readSetupPullRequestUrl(search["setup"]);
  const problems = dashboard?.problems ?? [];
  const recurringCount = problems.filter((problem) => problem.status === "active").length;
  const resolvedCount = problems.filter((problem) => problem.status === "resolved").length;
  const repositoryUrl = `${GITHUB_URL_PREFIX}${repository.owner}/${repository.name}`;

  return (
    <PageContainer>
      <RepositoryHeader
        owner={repository.owner}
        name={repository.name}
        defaultBranch={repository.defaultBranch}
        isActive={isActive}
        isAdded={isAdded}
      />
      {setupUrl ? (
        <p
          role="status"
          className="mt-6 flex items-center gap-2 rounded-panel border border-immune px-4 py-3 text-[14px] text-immune-text"
        >
          <CheckmarkCircle02Icon aria-hidden="true" className="size-4 shrink-0" />
          <span>
            Setup pull request opened: <a href={setupUrl}>{setupUrl}</a>
          </span>
        </p>
      ) : null}
      {isOutdated ? <RefreshForm owner={repository.owner} name={repository.name} /> : null}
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
        initialTab={initialTab}
      />
    </PageContainer>
  );
}
