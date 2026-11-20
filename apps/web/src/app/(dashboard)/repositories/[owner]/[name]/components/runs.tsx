import { Empty } from "@antibody/ui/empty";

import { formatIsoDate, humanizeIdentifier } from "@/utils/format";

import type { RunRow } from "@/lib/dashboard/schema";

type RunsProperties = {
  runs: RunRow[];
  repositoryUrl: string;
};

const COST_DIGITS = 4;

export function Runs({ runs, repositoryUrl }: RunsProperties) {
  if (runs.length === 0) {
    return (
      <Empty message="No run yet. The first run starts after the setup pull request is merged." />
    );
  }

  return (
    <ul className="divide-y divide-line border-y border-line">
      {runs.map((run) => (
        <li key={run.id} className="flex flex-wrap items-center justify-between gap-4 py-4">
          <a href={`${repositoryUrl}/actions`} className="text-bone-bright">
            {formatIsoDate(run.startedAt)}, {humanizeIdentifier(run.mode)}
          </a>
          <span className="font-mono text-[14px] text-bone">
            USD {run.costInDollars.toFixed(COST_DIGITS)}
          </span>
        </li>
      ))}
    </ul>
  );
}
