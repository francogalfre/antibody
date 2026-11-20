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
    <dl className="mt-8 grid grid-cols-3 gap-6 border-y border-line py-6">
      <div>
        <dt className="text-[13px] text-muted">Recurring problems</dt>
        <dd className="font-mono text-3xl text-infection-text">
          <Counter value={recurringCount} />
        </dd>
      </div>
      <div>
        <dt className="text-[13px] text-muted">Resolved problems</dt>
        <dd className="font-mono text-3xl text-immune-text">
          <Counter value={resolvedCount} />
        </dd>
      </div>
      <div>
        <dt className="text-[13px] text-muted">Cost of all runs, USD</dt>
        <dd className="font-mono text-3xl text-bone-bright">
          <Counter value={totalCostInDollars} decimalPlaces={COST_DIGITS} />
        </dd>
      </div>
    </dl>
  );
}
