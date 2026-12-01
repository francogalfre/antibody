import type {
  ChecklistInput,
  ChecklistItem,
  OnboardingInput,
  OnboardingStep,
  OnboardingStepId,
  StepState,
} from "@/lib/onboarding/schema";

const STEPS = [
  {
    id: "install",
    title: "Install the GitHub App",
    description:
      "Pick the repositories Antibody may read. It cannot change code without a pull request.",
    isDone: (input: OnboardingInput) => input.hasRepositories,
  },
  {
    id: "activate",
    title: "Turn on your repositories",
    description: "Use the switch on a project card. You can turn it off at any time.",
    isDone: (input: OnboardingInput) => input.hasActiveRepository,
  },
  {
    id: "key",
    title: "Add the model API key",
    description:
      "Create a key with a spending limit and save it once. Antibody shows only its last four characters.",
    isDone: (input: OnboardingInput) => input.hasKey,
  },
  {
    id: "schedule",
    title: "Pick how often it runs",
    description: "Weekly is the default. Open a repository, then Settings, to change it.",
    isDone: (input: OnboardingInput) => input.hasActiveRepository && input.hasKey,
  },
  {
    id: "run",
    title: "Wait for the first run",
    description:
      "Merge the setup pull request. The first run opens one small pull request with what it found.",
    isDone: (input: OnboardingInput) => input.hasRun,
  },
] satisfies {
  id: OnboardingStepId;
  title: string;
  description: string;
  isDone: (input: OnboardingInput) => boolean;
}[];

export function buildOnboardingSteps(input: OnboardingInput): OnboardingStep[] {
  const currentId = STEPS.find((step) => !step.isDone(input))?.id;

  return STEPS.map((step) => {
    const state: StepState = step.isDone(input)
      ? "done"
      : step.id === currentId
        ? "current"
        : "todo";

    return { id: step.id, title: step.title, description: step.description, state };
  });
}

export function isOnboardingComplete(input: OnboardingInput): boolean {
  return buildOnboardingSteps(input).every((step) => step.state === "done");
}

export function buildChecklist(input: ChecklistInput): ChecklistItem[] {
  return [
    {
      id: "key",
      label: "Key saved",
      detail: input.hasKey ? "A model key is saved for this account." : "No model key yet.",
      isDone: input.hasKey,
    },
    {
      id: "schedule",
      label: "Schedule saved",
      detail: input.scheduleLabel,
      isDone: true,
    },
    {
      id: "workflow",
      label: "Workflow added",
      detail: input.hasRun
        ? "The workflow ran at least once."
        : "Merge the setup pull request to add it.",
      isDone: input.hasRun,
    },
    {
      id: "active",
      label: "Active",
      detail: input.isActive ? "Antibody is on for this repository." : "Antibody is off.",
      isDone: input.isActive,
    },
  ];
}
