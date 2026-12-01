import Link from "next/link";

import { CircleIcon, Tick02Icon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";
import { mergeClassNames } from "@antibody/ui/classnames";

import { CopyButton } from "@/app/(dashboard)/components/copy";

import type { ChecklistItem } from "@/lib/onboarding/schema";

type ChecklistProperties = {
  items: ChecklistItem[];
  repositoryPath: string;
  cron: string | null;
};

type NextAction = {
  label: string;
  href: string;
};

function pickNextAction(items: ChecklistItem[], repositoryPath: string): NextAction | null {
  const missing = items.find((item) => !item.isDone);

  if (missing?.id === "key") {
    return { label: "Add the model key", href: `${repositoryPath}?tab=settings` };
  }

  if (missing?.id === "workflow") {
    return { label: "Open the setup pull request", href: `${repositoryPath}/setup` };
  }

  return null;
}

function buildSnippet(cron: string | null): string {
  const schedule = cron ? `  schedule:\n    - cron: "${cron}"\n` : "";

  return `on:\n${schedule}  workflow_dispatch:\n`;
}

export function Checklist({ items, repositoryPath, cron }: ChecklistProperties) {
  const isComplete = items.every((item) => item.isDone);
  const action = pickNextAction(items, repositoryPath);
  const isWorkflowMissing = items.some((item) => item.id === "workflow" && !item.isDone);
  const snippet = buildSnippet(cron);

  if (isComplete) {
    return null;
  }

  return (
    <section aria-labelledby="checklist-title" className="mt-6 rounded-panel border border-line">
      <div className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
        <h2 id="checklist-title" className="text-[15px] font-semibold text-bone-bright">
          Setup
        </h2>
        {action ? (
          <Button variant="primary" asChild>
            <Link href={action.href}>{action.label}</Link>
          </Button>
        ) : (
          <p className="text-[13px] text-muted">Turn the switch above to start.</p>
        )}
      </div>
      <ul className="grid gap-px border-t border-line bg-line sm:grid-cols-2 lg:grid-cols-4">
        {items.map((item) => (
          <li key={item.id} className="flex gap-3 bg-void px-5 py-4">
            <span
              aria-hidden="true"
              className={mergeClassNames(
                "mt-0.5 shrink-0",
                item.isDone ? "text-immune-text" : "text-muted",
              )}
            >
              {item.isDone ? <Tick02Icon className="size-4" /> : <CircleIcon className="size-4" />}
            </span>
            <div>
              <p className="text-[14px] font-medium text-bone-bright">
                {item.label}
                <span className="sr-only">{item.isDone ? ", done" : ", not done"}</span>
              </p>
              <p className="text-[13px] text-muted">{item.detail}</p>
            </div>
          </li>
        ))}
      </ul>
      {isWorkflowMissing ? (
        <div className="grid gap-3 border-t border-line px-5 py-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-[13px] text-muted">
              The setup pull request adds this to{" "}
              <code className="font-mono text-bone">.github/workflows/antibody.yml</code>. Copy it
              if you prefer to add it yourself.
            </p>
            <CopyButton text={snippet} label="Copy snippet" />
          </div>
          <pre className="overflow-x-auto rounded-control bg-surface px-4 py-3 font-mono text-[13px] text-bone">
            <code>{snippet}</code>
          </pre>
        </div>
      ) : null}
    </section>
  );
}
