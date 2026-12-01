import { describe, expect, test } from "bun:test";

import { assembleRunDetails } from "@/lib/runs/assemble";

import type { RunSources } from "@/lib/runs/schema";

const SOURCES: RunSources = {
  runs: [
    {
      id: "run-1",
      mode: "improvement",
      status: "succeeded",
      startedAt: new Date("2026-11-20T06:00:00Z"),
      costInDollars: 0.04,
      pullRequestNumber: 7,
      pullRequestUrl: "https://github.com/acme/shop/pull/7",
    },
    {
      id: "run-2",
      mode: "improvement",
      status: "succeeded",
      startedAt: new Date("2026-11-27T06:00:00Z"),
      costInDollars: 0,
      pullRequestNumber: null,
      pullRequestUrl: null,
    },
  ],
  pullRequests: [
    { number: 7, rung: "lint", riskTier: "low", state: "open", problemId: "problem-1" },
  ],
  problems: [
    { id: "problem-1", label: "Use the logger", status: "active", findingsCount: 4 },
    { id: "problem-2", label: "Missing validation", status: "active", findingsCount: 3 },
    { id: "problem-3", label: "Old rule", status: "resolved", findingsCount: 2 },
  ],
  evidence: [
    { problemId: "problem-1", commentUrl: "https://github.com/acme/shop/pull/1#c1" },
    { problemId: "problem-2", commentUrl: "https://github.com/acme/shop/pull/2#c2" },
  ],
  feedback: [
    { runId: "run-1", message: "Too broad.", createdAt: new Date("2026-11-21T00:00:00Z") },
  ],
};

describe("run details", () => {
  test("a run with a pull request carries what changed and the comments considered", () => {
    const [first] = assembleRunDetails(SOURCES);

    expect(first?.change?.problemLabel).toBe("Use the logger");
    expect(first?.consideredCommentUrls).toEqual(["https://github.com/acme/shop/pull/1#c1"]);
    expect(first?.consideredFindingsCount).toBe(4);
  });

  test("recurring problems without a pull request are listed as not addressed", () => {
    const [first] = assembleRunDetails(SOURCES);

    expect(first?.unaddressedProblems).toEqual([{ label: "Missing validation", findingsCount: 3 }]);
  });

  test("feedback is attached only to its run", () => {
    const [first, second] = assembleRunDetails(SOURCES);

    expect(first?.feedbackMessages).toEqual(["Too broad."]);
    expect(second?.feedbackMessages).toEqual([]);
  });

  test("a run without a pull request has no change", () => {
    const [, second] = assembleRunDetails(SOURCES);

    expect(second?.change).toBeNull();
    expect(second?.consideredCommentUrls).toEqual([]);
  });
});
