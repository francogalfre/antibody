import { Counter } from "@antibody/ui/counter";

import type { RunRow } from "@/lib/dashboard/schema";

type MetricsProperties = {
  recurringCount: number;
  resolvedCount: number;
  runs: RunRow[];
};

const COST_DIGITS = 4;

export function Metrics({ recurringCount, resolvedCount, runs }: MetricsProperties) {
  const totalCostInDollars = runs.reduce((total, run) => total + run.costInDollars, 0);

  return (
    <dl className="mt-8 grid grid-cols-1 divide-y divide-line rounded-panel border border-line sm:grid-cols-3 sm:divide-x sm:divide-y-0">
      <div className="px-5 py-4">
        <dt className="text-[13px] text-muted">Recurring problems</dt>
        <dd className="mt-1 font-mono text-[28px] leading-none text-infection-text">
          <Counter value={recurringCount} />
        </dd>
      </div>
      <div className="px-5 py-4">
        <dt className="text-[13px] text-muted">Resolved problems</dt>
        <dd className="mt-1 font-mono text-[28px] leading-none text-immune-text">
          <Counter value={resolvedCount} />
        </dd>
      </div>
      <div className="px-5 py-4">
        <dt className="text-[13px] text-muted">Cost of all runs, USD</dt>
        <dd className="mt-1 font-mono text-[28px] leading-none text-bone-bright">
          <Counter value={totalCostInDollars} decimalPlaces={COST_DIGITS} />
        </dd>
      </div>
    </dl>
  );
}
