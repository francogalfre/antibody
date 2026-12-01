import { countRunsPerMonth, estimateCost } from "@/lib/cost/estimate";
import { PRESET_NAMES } from "@/lib/cost/presets";

import type { CostRange } from "@/lib/cost/schema";
import type { ScheduleKind } from "@/lib/schedule/schema";

type CostEstimateProperties = {
  scheduleKind: ScheduleKind;
};

const COST_DIGITS = 2;

function formatRange(range: CostRange): string {
  return `USD ${range.lowInDollars.toFixed(COST_DIGITS)} to ${range.highInDollars.toFixed(COST_DIGITS)}`;
}

export function CostEstimate({ scheduleKind }: CostEstimateProperties) {
  const runsPerMonth = countRunsPerMonth(scheduleKind);

  return (
    <div className="grid gap-3">
      <table className="w-full max-w-xl text-left text-[15px]">
        <thead className="border-b border-line">
          <tr>
            <th scope="col" className="py-2 pr-3 text-[13px] font-medium text-muted">
              Model preset
            </th>
            <th scope="col" className="py-2 pr-3 text-[13px] font-medium text-muted">
              Per run
            </th>
            <th scope="col" className="py-2 text-[13px] font-medium text-muted">
              Per month
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {PRESET_NAMES.map((preset) => {
            const estimate = estimateCost(preset, scheduleKind);

            return (
              <tr key={preset}>
                <th scope="row" className="py-3 pr-3 font-medium capitalize text-bone">
                  {preset}
                </th>
                <td className="py-3 pr-3 font-mono text-[13px] text-bone">
                  {formatRange(estimate.perRun)}
                </td>
                <td className="py-3 font-mono text-[13px] text-bone">
                  {estimate.perMonth ? formatRange(estimate.perMonth) : "Depends on your runs"}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="max-w-xl text-[13px] text-muted">
        Estimate, not a quote. The low end is a quiet run that fixes one problem, the high end a
        busy run that fixes three. A run with no new comments costs nothing.
        {runsPerMonth === null
          ? " Manual runs have no monthly total."
          : ` Monthly figures assume ${runsPerMonth.toFixed(1)} runs a month.`}{" "}
        Prices are the model prices Antibody uses for its budget.
      </p>
    </div>
  );
}
