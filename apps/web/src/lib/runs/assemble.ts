import type {
  ProblemSource,
  PullRequestSource,
  RunChange,
  RunDetail,
  RunSource,
  RunSources,
} from "@/lib/runs/schema";

const ACTIVE_STATUS = "active";

function findPullRequest(sources: RunSources, run: RunSource): PullRequestSource | null {
  if (run.pullRequestNumber === null) {
    return null;
  }

  return (
    sources.pullRequests.find((candidate) => candidate.number === run.pullRequestNumber) ?? null
  );
}

function findProblem(sources: RunSources, pullRequest: PullRequestSource | null) {
  if (!pullRequest?.problemId) {
    return null;
  }

  return sources.problems.find((candidate) => candidate.id === pullRequest.problemId) ?? null;
}

function describeChange(
  pullRequest: PullRequestSource | null,
  problem: ProblemSource | null,
): RunChange | null {
  if (!pullRequest) {
    return null;
  }

  return {
    rung: pullRequest.rung,
    riskTier: pullRequest.riskTier,
    state: pullRequest.state,
    problemLabel: problem?.label ?? null,
  };
}

function listUnaddressedProblems(sources: RunSources) {
  const addressedIds = new Set(sources.pullRequests.map((candidate) => candidate.problemId));

  return sources.problems
    .filter((problem) => problem.status === ACTIVE_STATUS && !addressedIds.has(problem.id))
    .map((problem) => ({ label: problem.label, findingsCount: problem.findingsCount }));
}

export function assembleRunDetails(sources: RunSources): RunDetail[] {
  const unaddressedProblems = listUnaddressedProblems(sources);

  return sources.runs.map((run) => {
    const pullRequest = findPullRequest(sources, run);
    const problem = findProblem(sources, pullRequest);

    return {
      id: run.id,
      mode: run.mode,
      status: run.status,
      startedAt: run.startedAt,
      costInDollars: run.costInDollars,
      pullRequestNumber: run.pullRequestNumber,
      pullRequestUrl: run.pullRequestUrl,
      change: describeChange(pullRequest, problem),
      consideredCommentUrls: sources.evidence
        .filter((entry) => entry.problemId === problem?.id)
        .map((entry) => entry.commentUrl),
      consideredFindingsCount: problem?.findingsCount ?? 0,
      unaddressedProblems,
      feedbackMessages: sources.feedback
        .filter((entry) => entry.runId === run.id)
        .map((entry) => entry.message),
    };
  });
}
