import Link from "next/link";

import { Badge } from "@antibody/ui/badge";

import { humanizeIdentifier } from "@/utils/format";

import type { RepositoryRow } from "@/lib/dashboard/schema";
import type { AccessibleRepository } from "@/lib/github/schema";

type RepositoryListProperties = {
  accountLogin: string;
  repositories: AccessibleRepository[];
  rows: RepositoryRow[];
};

function describeTools(row: RepositoryRow | undefined): string {
  if (!row || row.auditScore === null) {
    return "Not diagnosed yet.";
  }

  const names = row.detectedTools.map((tool) => humanizeIdentifier(tool.name));

  return names.length > 0 ? names.join(", ") : "No tools detected.";
}

export function RepositoryList({ accountLogin, repositories, rows }: RepositoryListProperties) {
  return (
    <section className="mt-12">
      <h2 className="text-lg font-semibold tracking-tight text-bone-bright">{accountLogin}</h2>
      <ul className="mt-4 divide-y divide-line border-y border-line">
        {repositories.map((repository) => {
          const row = rows.find(
            (candidate) =>
              candidate.owner === repository.owner && candidate.name === repository.name,
          );

          return (
            <li
              key={repository.id}
              className="flex flex-wrap items-center justify-between gap-4 py-4"
            >
              <div>
                <Link
                  href={`/repositories/${repository.owner}/${repository.name}`}
                  className="font-mono text-[14px] text-bone-bright no-underline hover:underline"
                >
                  {repository.owner}/{repository.name}
                </Link>
                <p className="text-[13px] text-muted">{describeTools(row)}</p>
              </div>
              {row?.auditScore !== null && row?.auditScore !== undefined ? (
                <Badge>
                  <span className="font-mono">{row.auditScore}</span>/100
                </Badge>
              ) : null}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
