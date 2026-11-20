import { Dot } from "@antibody/ui/dot";
import { Empty } from "@antibody/ui/empty";

import type { Diagnosis } from "@/lib/diagnosis/schema";

type ReportProperties = {
  diagnosis: Diagnosis;
  repositoryUrl: string;
};

export function Report({ diagnosis, repositoryUrl }: ReportProperties) {
  const failingChecks = diagnosis.audit.checks.filter((check) => !check.is_passing);

  return (
    <div className="mt-8 grid gap-12">
      <section>
        <p className="font-mono text-5xl font-medium text-bone-bright">
          {diagnosis.audit.score}
          <span className="text-2xl text-muted">/100</span>
        </p>
        <p className="mt-2 text-muted">
          Harness score. {failingChecks.length} of {diagnosis.audit.checks.length} checks fail.
        </p>
      </section>
      <section>
        <h2 className="mb-4 text-lg font-semibold tracking-tight text-bone-bright">
          Failing checks
        </h2>
        {failingChecks.length === 0 ? (
          <Empty message="Every check passes. Nothing to fix in the harness." />
        ) : (
          <ul className="divide-y divide-line border-y border-line">
            {failingChecks.map((check) => (
              <li key={check.id} className="py-4">
                <div className="flex items-center gap-3">
                  <Dot isResolved={false} />
                  <span className="text-bone-bright">{check.title}</span>
                </div>
                <p className="mt-1 pl-5 text-[13px] text-muted">{check.detail}</p>
                <p className="pl-5 font-mono text-[13px] text-muted">
                  {check.evidence_paths.map((path) => (
                    <a key={path} href={`${repositoryUrl}/blob/HEAD/${path}`} className="mr-3">
                      {path}
                    </a>
                  ))}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section>
        <h2 className="mb-4 text-lg font-semibold tracking-tight text-bone-bright">
          Problems reviewers repeated in {diagnosis.lookback_in_days} days
        </h2>
        {diagnosis.top_problems.length === 0 ? (
          <Empty message="No recurring comments found in this period." />
        ) : (
          <ul className="divide-y divide-line border-y border-line">
            {diagnosis.top_problems.map((problem) => (
              <li
                key={problem.group_fingerprint}
                className="flex flex-wrap items-center gap-x-4 gap-y-2 py-4"
              >
                <Dot isResolved={false} />
                <span className="min-w-0 flex-1 text-bone-bright">{problem.label}</span>
                <span className="font-mono text-[13px] text-muted">
                  {problem.finding_count} comments, {problem.pull_request_count} PRs
                </span>
                <span className="flex basis-full gap-3 pl-5 text-[13px]">
                  {problem.evidence_urls.slice(0, 3).map((url, index) => (
                    <a key={url} href={url} className="font-mono text-muted hover:text-bone-bright">
                      comment {index + 1}
                    </a>
                  ))}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
