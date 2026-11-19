import { setupFormSchema } from "@/setup/schema";

import type { SetupChoices } from "@/setup/schema";

const CHECKED_VALUE = "on";

export function parseSetupForm(form: FormData): SetupChoices {
  return setupFormSchema.parse({
    owner: form.get("owner"),
    name: form.get("name"),
    agents: form.getAll("agents"),
    frequencyInDays: form.get("frequencyInDays"),
    modelProvider: form.get("modelProvider"),
    modelPreset: form.get("modelPreset"),
    budgetInDollars: form.get("budgetInDollars"),
    isTrialEnabled: form.get("isTrialEnabled") === CHECKED_VALUE,
    isStatisticsOptedIn: form.get("isStatisticsOptedIn") === CHECKED_VALUE,
  });
}
