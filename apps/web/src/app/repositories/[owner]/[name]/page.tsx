import Link from "next/link";

import { Button } from "@/components/ui/button";
import { loadDashboard } from "@/dashboard/queries";
import { Problems } from "@/dashboard/problems";
import { PullRequests } from "@/dashboard/pullrequests";
import { Runs } from "@/dashboard/runs";
import { requireRepositoryAccess } from "@/organization/lookup";
import { readSetupPullRequestUrl } from "@/setup/redirect";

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

  const setupUrl = readSetupPullRequestUrl(search["setup"]);
  const activeCount =
    dashboard?.problems.filter((problem) => problem.status === "active").length ?? 0;
  const repositoryUrl = `${GITHUB_URL_PREFIX}${repository.owner}/${repository.name}`;

  return (
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="font-mono text-3xl font-medium text-bone-bright">
          {repository.owner}/{repository.name}
        </h1>
        <div className="flex gap-3">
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
      <p className="mt-6 font-mono text-[13px] text-muted">{activeCount} recurring problems</p>
      <h2 className="mt-12 mb-4 text-lg font-semibold tracking-tight text-bone-bright">Problems</h2>
      <Problems problems={dashboard?.problems ?? []} evidence={dashboard?.evidence ?? []} />
      <h2 className="mt-12 mb-4 text-lg font-semibold tracking-tight text-bone-bright">
        Pull requests
      </h2>
      <PullRequests pullRequests={dashboard?.pullRequests ?? []} />
      <h2 className="mt-12 mb-4 text-lg font-semibold tracking-tight text-bone-bright">Runs</h2>
      <Runs runs={dashboard?.runs ?? []} repositoryUrl={repositoryUrl} />
    </main>
  );
}
