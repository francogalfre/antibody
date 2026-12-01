import { buildScheduleCron } from "@/lib/schedule/cron";
import { deriveFrequencyInDays } from "@/lib/schedule/frequency";

import type { RepositorySchedule } from "@/lib/schedule/schema";
import type { SetupChoices, SetupDeployment } from "@/lib/setup/schema";

const PLACEHOLDER_PATTERN = /__ANTIBODY_[A-Z_]+__/g;
const MANUAL_TRIGGER = "  workflow_dispatch:";

export function buildTriggers(schedule: RepositorySchedule): string {
  const cron = buildScheduleCron(schedule);

  if (cron === null) {
    return MANUAL_TRIGGER;
  }

  return `  schedule:\n    - cron: "${cron}"\n${MANUAL_TRIGGER}`;
}

export function buildReplacements(
  choices: SetupChoices,
  deployment: SetupDeployment,
): Map<string, string> {
  const schedule = { kind: choices.scheduleKind, weekday: choices.scheduleWeekday };

  return new Map([
    ["__ANTIBODY_SUPPORTED_AGENTS__", `[${choices.agents.join(", ")}]`],
    ["__ANTIBODY_FREQUENCY_IN_DAYS__", String(deriveFrequencyInDays(choices.scheduleKind))],
    ["__ANTIBODY_MODEL_PROVIDER__", choices.modelProvider],
    ["__ANTIBODY_MODEL_PRESET__", choices.modelPreset],
    ["__ANTIBODY_BUDGET_IN_DOLLARS__", String(choices.budgetInDollars)],
    ["__ANTIBODY_TRIAL_ENABLED__", String(choices.isTrialEnabled)],
    ["__ANTIBODY_TRIGGERS__", buildTriggers(schedule)],
    ["__ANTIBODY_ACTION_REFERENCE__", deployment.actionReference],
    ["__ANTIBODY_API_URL__", deployment.apiUrl],
  ]);
}

export function renderTemplate(source: string, replacements: Map<string, string>): string {
  return source.replace(PLACEHOLDER_PATTERN, (placeholder) => {
    const replacement = replacements.get(placeholder);

    if (replacement === undefined) {
      throw new Error(`Template placeholder has no replacement: ${placeholder}`);
    }

    return replacement;
  });
}
