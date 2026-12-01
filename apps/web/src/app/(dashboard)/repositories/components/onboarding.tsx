import Link from "next/link";

import { Tick02Icon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";
import { mergeClassNames } from "@antibody/ui/classnames";

import type { OnboardingStep, OnboardingStepId } from "@/lib/onboarding/schema";

type OnboardingProperties = {
  steps: OnboardingStep[];
  installUrl: string;
  repositoryPath: string | null;
};

type StepAction = {
  label: string;
  href: string;
  isExternal: boolean;
};

function buildAction(id: OnboardingStepId, installUrl: string, repositoryPath: string | null) {
  const actions = {
    install: { label: "Install the GitHub App", href: installUrl, isExternal: true },
    activate: { label: "Choose a repository", href: "#repositories", isExternal: false },
    key: { label: "Add the API key", href: "/settings", isExternal: false },
    schedule: {
      label: "Pick the schedule",
      href: repositoryPath ? `${repositoryPath}?tab=settings` : "#repositories",
      isExternal: false,
    },
    run: {
      label: "Open the setup pull request",
      href: repositoryPath ? `${repositoryPath}/setup` : "#repositories",
      isExternal: false,
    },
  } satisfies Record<OnboardingStepId, StepAction>;

  return actions[id];
}

function StepMarker({ step, position }: { step: OnboardingStep; position: number }) {
  return (
    <span
      aria-hidden="true"
      className={mergeClassNames(
        "flex size-7 shrink-0 items-center justify-center rounded-full border font-mono text-[12px] motion-colors",
        step.state === "done" && "border-immune text-immune-text",
        step.state === "current" && "border-bone-bright bg-bone-bright text-void",
        step.state === "todo" && "border-line-strong text-muted",
      )}
    >
      {step.state === "done" ? <Tick02Icon className="size-4" /> : position}
    </span>
  );
}

export function Onboarding({ steps, installUrl, repositoryPath }: OnboardingProperties) {
  const doneCount = steps.filter((step) => step.state === "done").length;

  return (
    <section aria-labelledby="onboarding-title" className="mt-8 rounded-panel border border-line">
      <div className="flex flex-wrap items-baseline justify-between gap-2 border-b border-line px-5 py-4">
        <h2 id="onboarding-title" className="text-[16px] font-semibold text-bone-bright">
          Get started with Antibody
        </h2>
        <p className="font-mono text-[13px] text-muted">
          {doneCount} of {steps.length} done
        </p>
      </div>
      <ol className="divide-y divide-line">
        {steps.map((step, index) => {
          const action = buildAction(step.id, installUrl, repositoryPath);

          return (
            <li
              key={step.id}
              aria-current={step.state === "current" ? "step" : undefined}
              className={mergeClassNames(
                "flex flex-wrap items-center gap-4 px-5 py-4 motion-colors",
                step.state === "current" && "bg-surface",
              )}
            >
              <StepMarker step={step} position={index + 1} />
              <div className="min-w-0 flex-1 basis-60">
                <p
                  className={mergeClassNames(
                    "text-[15px] font-medium",
                    step.state === "todo" ? "text-muted" : "text-bone-bright",
                  )}
                >
                  {step.title}
                </p>
                {step.state === "todo" ? null : (
                  <p className="text-[13px] text-muted">{step.description}</p>
                )}
              </div>
              {step.state === "current" ? (
                <Button variant="primary" asChild>
                  {action.isExternal ? (
                    <a href={action.href}>{action.label}</a>
                  ) : (
                    <Link href={action.href}>{action.label}</Link>
                  )}
                </Button>
              ) : null}
            </li>
          );
        })}
      </ol>
    </section>
  );
}
