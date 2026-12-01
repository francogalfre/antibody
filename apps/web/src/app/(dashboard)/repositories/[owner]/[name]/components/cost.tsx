import { countRunsPerMonth, estimateCost } from "@/lib/cost/estimate";
import { PRESET_NAMES } from "@/lib/cost/presets";

import type { CostRange } from "@/lib/cost/schema";
import type { ScheduleKind } from "@/lib/schedule/schema";

type CostEstimateProperties = {
  scheduleKind: ScheduleKind;
};

const COST_DIGITS = 2;
const PERCENT = 100;

function formatDollars(amountInDollars: number): string {
  return amountInDollars.toFixed(COST_DIGITS);
}

function pickRange(perRun: CostRange, perMonth: CostRange | null): CostRange {
  return perMonth ?? perRun;
}

export function CostEstimate({ scheduleKind }: CostEstimateProperties) {
  const runsPerMonth = countRunsPerMonth(scheduleKind);
  const estimates = PRESET_NAMES.map((preset) => ({
    preset,
    estimate: estimateCost(preset, scheduleKind),
  }));
  const ceilingInDollars = Math.max(
    ...estimates.map(({ estimate }) => pickRange(estimate.perRun, estimate.perMonth).highInDollars),
  );

  return (
    <div className="grid max-w-2xl gap-4">
      <ul className="divide-y divide-line rounded-panel border border-line">
        {estimates.map(({ preset, estimate }) => {
          const range = pickRange(estimate.perRun, estimate.perMonth);
          const left = (range.lowInDollars / ceilingInDollars) * PERCENT;
          const width = Math.max(
            ((range.highInDollars - range.lowInDollars) / ceilingInDollars) * PERCENT,
            2,
          );

          return (
            <li
              key={preset}
              className="grid gap-3 px-4 py-4 sm:grid-cols-[7rem_1fr_auto] sm:items-center"
            >
              <p className="font-medium text-bone-bright capitalize">{preset}</p>
              <div
                role="img"
                aria-label={`${preset} costs between ${formatDollars(range.lowInDollars)} and ${formatDollars(range.highInDollars)} dollars ${runsPerMonth === null ? "per run" : "per month"}`}
                className="relative h-1.5 rounded-full bg-line"
              >
                <div
                  className="absolute inset-y-0 rounded-full bg-bone-bright"
                  style={{ left: `${left}%`, width: `${width}%` }}
                />
              </div>
              <p className="font-mono text-[13px] text-bone sm:text-right">
                USD {formatDollars(range.lowInDollars)} to {formatDollars(range.highInDollars)}
                <span className="block text-[12px] text-muted">
                  {runsPerMonth === null
                    ? "per run"
                    : `per month, ${formatDollars(estimate.perRun.lowInDollars)} to ${formatDollars(estimate.perRun.highInDollars)} a run`}
                </span>
              </p>
            </li>
          );
        })}
      </ul>
      <p className="text-[13px] text-muted">
        Estimate, not a quote. The low end is a quiet run that fixes one problem, the high end a
        busy run that fixes three. A run with no new comments costs nothing.
        {runsPerMonth === null
          ? " Manual runs have no monthly total, so the range is per run."
          : ` Monthly figures assume ${runsPerMonth.toFixed(1)} runs a month.`}{" "}
        Prices are the model prices Antibody uses for its budget.
      </p>
    </div>
  );
}
