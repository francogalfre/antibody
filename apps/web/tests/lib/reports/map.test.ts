import { describe, expect, test } from "bun:test";

import { reportSchema } from "@antibody/contracts/report";

import { MAXIMUM_LABEL_LENGTH } from "@/lib/reports/limits";
import { mapReportToDrafts, parsePullRequestNumber } from "@/lib/reports/map";

const FINGERPRINT = "fingerprint-1";

function buildReport(pullRequestUrl: string, evidenceUrl: string, label = "Use the logger") {
  return reportSchema.parse({
    repository: "acme/shop",
    mode: "improvement",
    started_at: "2026-11-18T10:00:00+00:00",
    finished_at: "2026-11-18T10:05:00+00:00",
    findings_count: 2,
    groups: [
      {
        id: "group-1",
        fingerprint: FINGERPRINT,
        label,
        pull_request_count: 2,
        findings: [
          finding("c1", "2026-11-10T10:00:00+00:00", evidenceUrl),
          finding("c2", "2026-11-12T10:00:00+00:00", "https://example.com/not-github"),
        ],
      },
    ],
    patches: [
      {
        mode: "improvement",
        group_fingerprint: FINGERPRINT,
        rung: "lint_rule",
        risk_tier: "standard",
        title: "Antibody: use the logger",
        summary: "summary",
        reasoning: "reasoning",
        files: [{ path: ".oxlintrc.json", action: "replace", content: "{}", reason: "rule" }],
        evidence_urls: [],
      },
    ],
    outcomes: [
      {
        group_fingerprint: FINGERPRINT,
        kind: "patch_ready",
        pull_request_url: pullRequestUrl,
      },
    ],
    measurements: [
      {
        path: ".oxlintrc.json",
        group_fingerprint: FINGERPRINT,
        effect: "effective",
        findings_before_count: 4,
        findings_after_count: 0,
      },
    ],
    skipped_group_fingerprints: [],
    cost_in_dollars: 0.04,
  });
}

function finding(id: string, createdAt: string, url: string) {
  return {
    id,
    source: "human",
    origin: "review_thread",
    repository: "acme/shop",
    pull_request_number: 12,
    author_login: "reviewer",
    body: "full comment text that must never be stored",
    path: "src/a.ts",
    line: 3,
    url,
    created_at: createdAt,
  };
}

describe("report mapping", () => {
  test("a group becomes a resolved problem when its measurement is effective", () => {
    const drafts = mapReportToDrafts(
      buildReport(
        "https://github.com/acme/shop/pull/30",
        "https://github.com/acme/shop/pull/12#r1",
      ),
    );

    const [problem] = drafts.problems;

    expect(problem?.status).toBe("resolved");
    expect(problem?.findingsCount).toBe(2);
    expect(problem?.firstSeenAt.toISOString()).toBe("2026-11-10T10:00:00.000Z");
  });

  test("evidence keeps only github links and never the comment text", () => {
    const drafts = mapReportToDrafts(
      buildReport(
        "https://github.com/acme/shop/pull/30",
        "https://github.com/acme/shop/pull/12#r1",
      ),
    );

    const [problem] = drafts.problems;

    expect(problem?.evidence).toEqual([
      { githubCommentId: "c1", commentUrl: "https://github.com/acme/shop/pull/12#r1" },
    ]);
    expect(JSON.stringify(drafts)).not.toContain("full comment text");
  });

  test("a ready patch becomes a pull request with its rung and risk tier", () => {
    const drafts = mapReportToDrafts(
      buildReport(
        "https://github.com/acme/shop/pull/30",
        "https://github.com/acme/shop/pull/12#r1",
      ),
    );

    expect(drafts.pullRequests).toEqual([
      {
        problemFingerprint: FINGERPRINT,
        number: 30,
        url: "https://github.com/acme/shop/pull/30",
        title: "Antibody: use the logger",
        mode: "improvement",
        rung: "lint_rule",
        riskTier: "standard",
      },
    ]);
  });

  test("a pull request url from another repository is dropped", () => {
    const drafts = mapReportToDrafts(
      buildReport(
        "https://github.com/evil/other/pull/30",
        "https://github.com/acme/shop/pull/12#r1",
      ),
    );

    expect(drafts.pullRequests).toEqual([]);
  });

  test("a label longer than the cap is cut", () => {
    const drafts = mapReportToDrafts(
      buildReport(
        "https://github.com/acme/shop/pull/30",
        "https://github.com/acme/shop/pull/12#r1",
        "x".repeat(MAXIMUM_LABEL_LENGTH * 3),
      ),
    );

    expect(drafts.problems[0]?.label).toHaveLength(MAXIMUM_LABEL_LENGTH);
  });

  test("the pull request number is read from the url", () => {
    expect(parsePullRequestNumber("https://github.com/acme/shop/pull/7")).toBe(7);
    expect(parsePullRequestNumber("https://github.com/acme/shop/issues/7")).toBeNull();
  });
});
