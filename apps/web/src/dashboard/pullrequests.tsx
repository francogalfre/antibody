import { Empty } from "@/components/empty";
import { Tag } from "@/components/tag";

import type { PullRequestRow } from "@/dashboard/schema";

type PullRequestsProperties = {
  pullRequests: PullRequestRow[];
};

function describeEffect(row: PullRequestRow) {
  if (row.effect === "effective") {
    return <Tag tone="immune">Worked</Tag>;
  }

  if (row.effect === "ineffective") {
    return <Tag tone="infection">Did not work</Tag>;
  }

  return <Tag>Not measured yet</Tag>;
}

function describeCounts(row: PullRequestRow): string {
  if (row.findingsBeforeCount === null || row.findingsAfterCount === null) {
    return "";
  }

  return `${row.findingsBeforeCount} comments before, ${row.findingsAfterCount} after`;
}

export function PullRequests({ pullRequests }: PullRequestsProperties) {
  if (pullRequests.length === 0) {
    return <Empty message="Antibody has not opened a pull request here yet." />;
  }

  return (
    <ul className="divide-y divide-line border-y border-line">
      {pullRequests.map((row) => (
        <li key={row.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 py-4">
          <a href={row.url} className="font-mono text-[14px] text-bone-bright">
            #{row.number}
          </a>
          <span className="font-mono text-[13px] text-muted">
            {row.rung.replaceAll("_", " ")}, {row.riskTier.replaceAll("_", " ")}
          </span>
          <span className="flex-1 font-mono text-[13px] text-muted">{describeCounts(row)}</span>
          <Tag tone={row.state === "merged" ? "immune" : "neutral"}>{row.state}</Tag>
          {describeEffect(row)}
        </li>
      ))}
    </ul>
  );
}
