import { summarizeActivity } from "@/lib/dashboard/summarize";
import { humanizeIdentifier } from "@/utils/format";

import type { ProjectCard, RepositoryRow } from "@/lib/dashboard/schema";
import type { AccessibleRepository } from "@/lib/github/schema";

type ActivitySources = {
  runSummaries: { repositoryId: string; status: string; startedAt: Date }[];
  pullRequestSummaries: { repositoryId: string; state: string }[];
};

export type ProjectTotals = {
  repositoryCount: number;
  activeCount: number;
  pullRequestCount: number;
};

export function buildProjectCards(
  repositories: AccessibleRepository[],
  rows: RepositoryRow[],
  sources: ActivitySources,
): ProjectCard[] {
  return repositories.map((repository) => {
    const row = rows.find(
      (candidate) => candidate.owner === repository.owner && candidate.name === repository.name,
    );

    return {
      owner: repository.owner,
      name: repository.name,
      defaultBranch: repository.defaultBranch,
      isAdded: row?.setupPullRequestUrl != null,
      isActive: row?.isActive ?? false,
      auditScore: row?.auditScore ?? null,
      tools: row?.detectedTools.map((tool) => humanizeIdentifier(tool.name)) ?? [],
      ...summarizeActivity(row?.id ?? "", sources.runSummaries, sources.pullRequestSummaries),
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

export function totalProjects(cards: ProjectCard[]): ProjectTotals {
  return {
    repositoryCount: cards.length,
    activeCount: cards.filter((card) => card.isActive).length,
    pullRequestCount: cards.reduce((total, card) => total + card.pullRequestCount, 0),
  };
}

const HEALTHY_SCORE = 70;
const FAILING_SCORE = 50;

export type CardTone = "problem" | "immune" | "neutral";

export function pickCardTone(card: ProjectCard): CardTone {
  if (card.lastRunStatus === "failed") {
    return "problem";
  }

  if (card.lastRunStatus === "succeeded") {
    return "immune";
  }

  if (card.auditScore === null) {
    return "neutral";
  }

  if (card.auditScore < FAILING_SCORE) {
    return "problem";
  }

  return card.auditScore >= HEALTHY_SCORE ? "immune" : "neutral";
}
