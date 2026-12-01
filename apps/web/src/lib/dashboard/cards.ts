import { humanizeIdentifier } from "@/utils/format";

import type { ProjectCard, RepositoryRow } from "@/lib/dashboard/schema";
import type { AccessibleRepository } from "@/lib/github/schema";

function summarizeTools(row: RepositoryRow | undefined): string {
  if (!row || row.auditScore === null) {
    return "Not diagnosed yet.";
  }

  const names = row.detectedTools.map((tool) => humanizeIdentifier(tool.name));

  return names.length > 0 ? names.join(", ") : "No tools detected.";
}

export function buildProjectCards(
  repositories: AccessibleRepository[],
  rows: RepositoryRow[],
): ProjectCard[] {
  return repositories.map((repository) => {
    const row = rows.find(
      (candidate) => candidate.owner === repository.owner && candidate.name === repository.name,
    );

    return {
      owner: repository.owner,
      name: repository.name,
      isActive: row?.isActive ?? false,
      auditScore: row?.auditScore ?? null,
      toolsSummary: summarizeTools(row),
    };
  });
}

export function filterProjectCards(
  cards: ProjectCard[],
  search: string,
  owner: string,
): ProjectCard[] {
  const query = search.trim().toLowerCase();

  return cards.filter((card) => {
    const isOwnerMatch = owner === "" || card.owner === owner;
    const isSearchMatch = `${card.owner}/${card.name}`.toLowerCase().includes(query);

    return isOwnerMatch && isSearchMatch;
  });
}
