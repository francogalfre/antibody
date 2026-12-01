import type { ProjectTotals } from "@/lib/dashboard/cards";

type SummaryProperties = {
  totals: ProjectTotals;
};

export function Summary({ totals }: SummaryProperties) {
  return (
    <dl className="mt-3 flex flex-wrap gap-x-6 gap-y-1 text-[14px]">
      <div className="flex items-baseline gap-1.5">
        <dd className="font-mono text-bone-bright">{totals.repositoryCount}</dd>
        <dt className="text-muted">repositories</dt>
      </div>
      <div className="flex items-baseline gap-1.5">
        <dd className="font-mono text-bone-bright">{totals.activeCount}</dd>
        <dt className="text-muted">active</dt>
      </div>
      <div className="flex items-baseline gap-1.5">
        <dd className="font-mono text-bone-bright">{totals.pullRequestCount}</dd>
        <dt className="text-muted">pull requests opened</dt>
      </div>
    </dl>
  );
}
