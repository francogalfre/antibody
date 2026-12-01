"use client";

import { Badge } from "@antibody/ui/badge";
import { Dialog } from "@antibody/ui/dialog/root";
import { DialogContent } from "@antibody/ui/dialog/content";
import { DialogDescription } from "@antibody/ui/dialog/description";
import { DialogHeader } from "@antibody/ui/dialog/header";
import { DialogTitle } from "@antibody/ui/dialog/title";

import { RunSection } from "@/app/(dashboard)/repositories/[owner]/[name]/components/runsection";
import { formatIsoDate, humanizeIdentifier } from "@/utils/format";

import type { RunDetail } from "@/lib/runs/schema";

type RunDialogProperties = {
  run: RunDetail | null;
  repositoryUrl: string;
  onClose: () => void;
};

const COST_DIGITS = 4;
const COMMENT_LINKS_SHOWN = 10;

function renderChange(run: RunDetail) {
  if (!run.change) {
    return <p className="text-muted">This run did not open a pull request.</p>;
  }

  const { problemLabel, rung, riskTier, state } = run.change;

  return (
    <p>
      {problemLabel ? `${problemLabel}. ` : ""}
      Layer {humanizeIdentifier(rung)}, risk {humanizeIdentifier(riskTier)}. Pull request {state}.
    </p>
  );
}

function renderComments(run: RunDetail) {
  if (run.consideredCommentUrls.length === 0) {
    return <p className="text-muted">No comment is linked to this run.</p>;
  }

  return (
    <>
      <p className="text-muted">
        {run.consideredFindingsCount} comments in the problem this run addressed.
      </p>
      <ul className="mt-2 flex flex-wrap gap-3">
        {run.consideredCommentUrls.slice(0, COMMENT_LINKS_SHOWN).map((url, index) => (
          <li key={url}>
            <a href={url} className="font-mono text-[13px]">
              comment {index + 1}
            </a>
          </li>
        ))}
      </ul>
    </>
  );
}

function renderUnaddressed(run: RunDetail) {
  if (run.unaddressedProblems.length === 0) {
    return <p className="text-muted">Every recurring problem has a pull request.</p>;
  }

  return (
    <ul className="grid gap-1">
      {run.unaddressedProblems.map((problem) => (
        <li key={problem.label} className="flex justify-between gap-3">
          <span>{problem.label}</span>
          <span className="font-mono text-[13px] text-infection-text">
            {problem.findingsCount} comments
          </span>
        </li>
      ))}
    </ul>
  );
}

function renderFeedback(run: RunDetail) {
  if (run.feedbackMessages.length === 0) {
    return <p className="text-muted">No feedback sent for this run.</p>;
  }

  return (
    <ul className="grid gap-2">
      {run.feedbackMessages.map((message) => (
        <li key={message}>{message}</li>
      ))}
    </ul>
  );
}

export function RunDialog({ run, repositoryUrl, onClose }: RunDialogProperties) {
  return (
    <Dialog open={run !== null} onOpenChange={(isOpen) => (isOpen ? undefined : onClose())}>
      <DialogContent className="max-h-[85vh] max-w-xl overflow-y-auto">
        {run ? (
          <>
            <DialogHeader>
              <DialogTitle>Run of {formatIsoDate(run.startedAt)}</DialogTitle>
              <DialogDescription>
                {humanizeIdentifier(run.mode)} run. <a href={`${repositoryUrl}/actions`}>Actions</a>
              </DialogDescription>
            </DialogHeader>
            <dl className="grid grid-cols-3 gap-4 border-y border-line py-4 text-[13px]">
              <div>
                <dt className="text-muted">Pull request</dt>
                <dd className="font-mono">
                  {run.pullRequestUrl ? (
                    <a href={run.pullRequestUrl}>#{run.pullRequestNumber}</a>
                  ) : (
                    "None"
                  )}
                </dd>
              </div>
              <div>
                <dt className="text-muted">Status</dt>
                <dd>
                  <Badge>{humanizeIdentifier(run.status)}</Badge>
                </dd>
              </div>
              <div>
                <dt className="text-muted">Cost, USD</dt>
                <dd className="font-mono">{run.costInDollars.toFixed(COST_DIGITS)}</dd>
              </div>
            </dl>
            <RunSection title="Comments considered">{renderComments(run)}</RunSection>
            <RunSection title="What changed">{renderChange(run)}</RunSection>
            <RunSection title="Recurring problems with no pull request yet">
              {renderUnaddressed(run)}
            </RunSection>
            <RunSection title="Feedback sent">{renderFeedback(run)}</RunSection>
          </>
        ) : null}
      </DialogContent>
    </Dialog>
  );
}
