import type { SetupChoices, SetupDeployment } from "@/lib/setup/schema";

const PLACEHOLDER_PATTERN = /__ANTIBODY_[A-Z_]+__/g;
export const SCHEDULE_HOUR = 6;

export function buildCronSchedule(frequencyInDays: number): string {
  if (frequencyInDays === 1) {
    return `0 ${SCHEDULE_HOUR} * * *`;
  }

  return `0 ${SCHEDULE_HOUR} */${frequencyInDays} * *`;
}

export function buildReplacements(
  choices: SetupChoices,
  deployment: SetupDeployment,
): Map<string, string> {
  return new Map([
    ["__ANTIBODY_SUPPORTED_AGENTS__", `[${choices.agents.join(", ")}]`],
    ["__ANTIBODY_FREQUENCY_IN_DAYS__", String(choices.frequencyInDays)],
    ["__ANTIBODY_MODEL_PROVIDER__", choices.modelProvider],
    ["__ANTIBODY_MODEL_PRESET__", choices.modelPreset],
    ["__ANTIBODY_BUDGET_IN_DOLLARS__", String(choices.budgetInDollars)],
    ["__ANTIBODY_TRIAL_ENABLED__", String(choices.isTrialEnabled)],
    ["__ANTIBODY_SCHEDULE__", buildCronSchedule(choices.frequencyInDays)],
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
