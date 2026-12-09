import { GitPullRequestIcon } from "hugeicons-react";

import { Empty } from "@antibody/ui/empty";
import { Badge } from "@antibody/ui/badge";

import { formatIsoDate, humanizeIdentifier } from "@/utils/format";

import type { PullRequestRow } from "@/lib/dashboard/schema";

type PullRequestsProperties = {
  pullRequests: PullRequestRow[];
};

function describeKind(row: PullRequestRow): string {
  if (row.mode === "initial_vaccine") {
    return "Vaccine";
  }

  if (row.mode === "improvement") {
    return "Improvement";
  }

  return row.mode === "upkeep" ? "Upkeep" : "Pull request";
}

function describeTitle(row: PullRequestRow): string {
  return row.title ?? `Pull request #${row.number}`;
}

function describeEffect(row: PullRequestRow) {
  if (row.effect === "effective") {
    return <Badge tone="immune">Worked</Badge>;
  }

  if (row.effect === "ineffective") {
    return <Badge tone="infection">Did not work</Badge>;
  }

  return <Badge>Not measured yet</Badge>;
}

function describeCounts(row: PullRequestRow): string {
  if (row.findingsBeforeCount === null || row.findingsAfterCount === null) {
    return "";
  }

  return `${row.findingsBeforeCount} comments before, ${row.findingsAfterCount} after`;
}

export function PullRequests({ pullRequests }: PullRequestsProperties) {
  if (pullRequests.length === 0) {
    return (
      <Empty
        icon={<GitPullRequestIcon className="size-6" />}
        title="No pull request yet"
        message="Antibody has not opened a pull request here yet. When it does, you can follow whether it worked."
      />
    );
  }

  return (
    <ul className="divide-y divide-line border-y border-line">
      {pullRequests.map((row) => (
        <li key={row.id} className="grid gap-2 py-4">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <a href={row.url} className="min-w-0 flex-1 text-[15px] text-bone-bright">
              {describeTitle(row)}
              <span className="ml-2 font-mono text-[13px] text-muted">#{row.number}</span>
            </a>
            <Badge tone={row.state === "merged" ? "immune" : "neutral"}>{row.state}</Badge>
            {describeEffect(row)}
          </div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 font-mono text-[13px] text-muted">
            <span>{describeKind(row)}</span>
            <span>
              {humanizeIdentifier(row.rung)}, {humanizeIdentifier(row.riskTier)}
            </span>
            <time dateTime={row.createdAt.toISOString()}>{formatIsoDate(row.createdAt)}</time>
            <span className="flex-1">{describeCounts(row)}</span>
          </div>
        </li>
      ))}
    </ul>
  );
}
