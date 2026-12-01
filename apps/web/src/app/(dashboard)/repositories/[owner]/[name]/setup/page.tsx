import { PageContainer } from "@/app/(dashboard)/components/container";
import { requireRepositoryAccess } from "@/lib/organization/lookup";
import { SetupForm } from "@/app/(dashboard)/repositories/[owner]/[name]/setup/components/form";

import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Add Antibody",
  description:
    "Pick agents, schedule and model, then Antibody opens a setup pull request you review.",
};

export default async function SetupPage(
  properties: PageProps<"/repositories/[owner]/[name]/setup">,
) {
  const { owner, name } = await properties.params;

  const { repository } = await requireRepositoryAccess(owner, name);

  return (
    <PageContainer size="narrow">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Add Antibody</h1>
      <p className="mt-2 text-bone">
        Opens one pull request on{" "}
        <span className="font-mono">
          {repository.owner}/{repository.name}
        </span>{" "}
        with .github/workflows/antibody.yml and .antibody/config.yml. Antibody never merges it. The
        model key is never written to a file: set the ANTIBODY_MODEL_KEY secret, or save a key in
        settings and the agent job fetches it with the GitHub OIDC token.
      </p>
      <SetupForm owner={repository.owner} name={repository.name} />
    </PageContainer>
  );
}
