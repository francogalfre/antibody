import { MAXIMUM_LABEL_LENGTH } from "@/lib/reports/limits";

import type {
  EvidenceDraft,
  MeasurementDraft,
  ProblemDraft,
  PullRequestDraft,
  Report,
  ReportDrafts,
  RunDraft,
} from "@/lib/reports/schema";

const GITHUB_URL_PREFIX = "https://github.com/";
const PULL_REQUEST_NUMBER_PATTERN = /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/pull\/(\d+)$/;
const EFFECTIVE = "effective";

type ReportGroup = Report["groups"][number];

function mapRun(report: Report): RunDraft {
  return {
    mode: report.mode,
    startedAt: new Date(report.started_at),
    finishedAt: new Date(report.finished_at),
    costInDollars: report.cost_in_dollars,
  };
}

function mapEvidence(group: ReportGroup): EvidenceDraft[] {
  return group.findings
    .filter((finding) => finding.url.startsWith(GITHUB_URL_PREFIX))
    .map((finding) => ({ githubCommentId: finding.id, commentUrl: finding.url }));
}

function listCreationTimes(group: ReportGroup): number[] {
  return group.findings.map((finding) => Date.parse(finding.created_at));
}

function mapProblem(group: ReportGroup, isResolved: boolean): ProblemDraft {
  const creationTimes = listCreationTimes(group);

  return {
    fingerprint: group.fingerprint,
    label: group.label.slice(0, MAXIMUM_LABEL_LENGTH),
    status: isResolved ? "resolved" : "active",
    findingsCount: group.findings.length,
    pullRequestCount: group.pull_request_count,
    firstSeenAt: new Date(Math.min(...creationTimes)),
    lastSeenAt: new Date(Math.max(...creationTimes)),
    evidence: mapEvidence(group),
  };
}

function listResolvedFingerprints(report: Report): Set<string> {
  return new Set(
    report.measurements
      .filter((measurement) => measurement.effect === EFFECTIVE)
      .map((measurement) => measurement.group_fingerprint),
  );
}

export function parsePullRequestNumber(url: string): number | null {
  const match = PULL_REQUEST_NUMBER_PATTERN.exec(url);

  return match?.[1] ? Number(match[1]) : null;
}

function mapPullRequests(report: Report): PullRequestDraft[] {
  return report.outcomes.flatMap((outcome) => {
    const url = outcome.pull_request_url;
    const number = url ? parsePullRequestNumber(url) : null;
    const patch = report.patches.find(
      (candidate) => candidate.group_fingerprint === outcome.group_fingerprint,
    );

    const isOwnRepository = url?.startsWith(`${GITHUB_URL_PREFIX}${report.repository}/pull/`);

    if (!url || !isOwnRepository || number === null || !patch) {
      return [];
    }

    return [
      {
        problemFingerprint: outcome.group_fingerprint,
        number,
        url,
        title: patch.title,
        mode: patch.mode,
        rung: patch.rung,
        riskTier: patch.risk_tier,
      },
    ];
  });
}

function mapMeasurements(report: Report): MeasurementDraft[] {
  return report.measurements.map((measurement) => ({
    problemFingerprint: measurement.group_fingerprint,
    effect: measurement.effect,
    findingsBeforeCount: measurement.findings_before_count,
    findingsAfterCount: measurement.findings_after_count,
  }));
}

export function mapReportToDrafts(report: Report): ReportDrafts {
  const resolved = listResolvedFingerprints(report);

  return {
    run: mapRun(report),
    problems: report.groups.map((group) => mapProblem(group, resolved.has(group.fingerprint))),
    pullRequests: mapPullRequests(report),
    measurements: mapMeasurements(report),
  };
}
