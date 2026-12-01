export type StepState = "done" | "current" | "todo";

export type OnboardingStepId = "install" | "activate" | "key" | "schedule" | "run";

export type OnboardingInput = {
  hasRepositories: boolean;
  hasActiveRepository: boolean;
  hasKey: boolean;
  hasRun: boolean;
};

export type OnboardingStep = {
  id: OnboardingStepId;
  title: string;
  description: string;
  state: StepState;
};

export type ChecklistInput = {
  isActive: boolean;
  hasKey: boolean;
  hasRun: boolean;
  scheduleLabel: string;
};

export type ChecklistItemId = "key" | "schedule" | "workflow" | "active";

export type ChecklistItem = {
  id: ChecklistItemId;
  label: string;
  detail: string;
  isDone: boolean;
};
