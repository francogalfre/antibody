import Link from "next/link";

import type { Metadata } from "next";

import { Button } from "@antibody/ui/button";
import { PageContainer } from "@/app/(dashboard)/components/container";
import { loadDiagnosis } from "@/lib/diagnosis/load";
import { Report } from "@/app/(dashboard)/repositories/[owner]/[name]/diagnosis/components/report";
import { requireRepositoryAccess } from "@/lib/organization/lookup";

export const metadata: Metadata = {
  title: "Diagnosis",
  description:
    "A free read of a repository harness: score, what is missing and the problems reviewers repeated.",
};

export default async function DiagnosisPage(
  properties: PageProps<"/repositories/[owner]/[name]/diagnosis">,
) {
  const { owner, name } = await properties.params;

  const access = await requireRepositoryAccess(owner, name);
  const outcome = await loadDiagnosis(access);

  const { repository } = access;
  const repositoryUrl = `https://github.com/${repository.owner}/${repository.name}`;

  return (
    <PageContainer size="narrow">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Diagnosis</h1>
        <Button variant="primary" asChild>
          <Link href={`/repositories/${repository.owner}/${repository.name}/setup`}>
            Add Antibody
          </Link>
        </Button>
      </div>
      <p className="mt-2 font-mono text-[14px] text-muted">
        {repository.owner}/{repository.name}
      </p>
      {outcome.kind === "ready" ? (
        <Report diagnosis={outcome.diagnosis} repositoryUrl={repositoryUrl} />
      ) : (
        <p className="mt-8 text-bone" role="alert">
          {outcome.message}
        </p>
      )}
    </PageContainer>
  );
}
