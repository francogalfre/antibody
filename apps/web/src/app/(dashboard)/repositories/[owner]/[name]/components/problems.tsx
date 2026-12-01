import { Alert02Icon } from "hugeicons-react";

import { Dot } from "@antibody/ui/dot";
import { Empty } from "@antibody/ui/empty";
import { Badge } from "@antibody/ui/badge";

import type { EvidenceRow, ProblemRow } from "@/lib/dashboard/schema";

const EVIDENCE_LINKS_SHOWN = 3;

type ProblemsProperties = {
  problems: ProblemRow[];
  evidence: EvidenceRow[];
};

export function Problems({ problems, evidence }: ProblemsProperties) {
  if (problems.length === 0) {
    return (
      <Empty
        icon={<Alert02Icon className="size-6" />}
        title="No recurring comments yet"
        message="The next run reads new review comments and CI failures and groups the ones that repeat."
      />
    );
  }

  return (
    <ul className="divide-y divide-line border-y border-line">
      {problems.map((problem) => {
        const links = evidence
          .filter((entry) => entry.problemId === problem.id)
          .slice(0, EVIDENCE_LINKS_SHOWN);
        const isResolved = problem.status === "resolved";

        return (
          <li key={problem.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 py-4">
            <Dot isResolved={isResolved} />
            <span className="min-w-0 flex-1 text-bone-bright">{problem.label}</span>
            <span className="font-mono text-[13px] text-muted">
              {problem.findingsCount} comments, {problem.pullRequestCount} PRs
            </span>
            <Badge tone={isResolved ? "immune" : "infection"}>
              {isResolved ? "Resolved" : "Recurring"}
            </Badge>
            <span className="flex basis-full gap-3 pl-5 text-[13px]">
              {links.map((link, index) => (
                <a
                  key={link.commentUrl}
                  href={link.commentUrl}
                  className="font-mono text-muted hover:text-bone-bright"
                >
                  comment {index + 1}
                </a>
              ))}
            </span>
          </li>
        );
      })}
    </ul>
  );
}
