import { Empty } from "@antibody/ui/empty";

import { PageContainer } from "@/app/(dashboard)/components/container";
import { FeedbackForm } from "@/app/(dashboard)/feedback/components/form";
import { feedbackSearchSchema } from "@/lib/feedback/schema";
import { listPullRequestRuns } from "@/lib/feedback/store";
import type { Metadata } from "next";

import { requireRepositoryAccess } from "@/lib/organization/lookup";

export const metadata: Metadata = {
  title: "Feedback",
  description: "Tell Antibody what you think of a pull request it opened.",
};

const REPOSITORY_SEPARATOR = "/";

export default async function FeedbackPage(properties: PageProps<"/feedback">) {
  const search = feedbackSearchSchema.parse(await properties.searchParams);
  const repository = search.repository;
  const [owner, name, ...rest] = repository.split(REPOSITORY_SEPARATOR);

  if (!owner || !name || rest.length > 0) {
    return (
      <PageContainer size="narrow">
        <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Feedback</h1>
        <Empty message="Open the link from a pull request opened by Antibody." />
      </PageContainer>
    );
  }

  const { organization, repository: accessible } = await requireRepositoryAccess(owner, name);
  const runs = await listPullRequestRuns(
    organization.organizationId,
    accessible.owner,
    accessible.name,
  );

  return (
    <PageContainer size="narrow">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Feedback</h1>
      <p className="mt-2 text-[13px] text-muted">
        Tell us what you think of a pull request Antibody opened in {accessible.owner}/
        {accessible.name}.
      </p>
      {search.saved === "1" ? (
        <p role="status" className="mt-6 text-[13px] text-bone">
          Thanks. Your feedback is saved.
        </p>
      ) : null}
      <div className="mt-8">
        {runs.length === 0 ? (
          <Empty message="Antibody has not opened a pull request in this repository yet." />
        ) : (
          <FeedbackForm owner={accessible.owner} name={accessible.name} runs={runs} />
        )}
      </div>
    </PageContainer>
  );
}
