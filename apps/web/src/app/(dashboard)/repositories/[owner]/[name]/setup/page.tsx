import { PageContainer } from "@/app/(dashboard)/components/container";
import { listRepositoryRows } from "@/lib/dashboard/queries";
import { requireRepositoryAccess } from "@/lib/organization/lookup";
import { SetupForm } from "@/app/(dashboard)/repositories/[owner]/[name]/setup/components/form";

import type { Metadata } from "next";

import type { RepositorySchedule } from "@/lib/schedule/schema";

const DEFAULT_WEEKDAY = 1;

export const metadata: Metadata = {
  title: "Add Antibody",
  description:
    "Pick agents, schedule and model, then Antibody opens a setup pull request you review.",
};

export default async function SetupPage(
  properties: PageProps<"/repositories/[owner]/[name]/setup">,
) {
  const { owner, name } = await properties.params;

  const { organization, repository } = await requireRepositoryAccess(owner, name);

  const rows = await listRepositoryRows(organization.organizationId);
  const row = rows.find(
    (candidate) => candidate.owner === repository.owner && candidate.name === repository.name,
  );
  const schedule: RepositorySchedule = {
    kind: row?.scheduleKind ?? "weekly",
    weekday: row?.scheduleWeekday ?? DEFAULT_WEEKDAY,
  };

  return (
    <PageContainer size="narrow">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Add Antibody</h1>
      <p className="mt-2 text-bone">
        Opens one pull request on{" "}
        <span className="font-mono">
          {repository.owner}/{repository.name}
        </span>{" "}
        with your choices below. You review and merge it, then add the model key.
      </p>
      <SetupForm owner={repository.owner} name={repository.name} schedule={schedule} />
    </PageContainer>
  );
}
