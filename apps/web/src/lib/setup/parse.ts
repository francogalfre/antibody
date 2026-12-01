import { setupFormSchema } from "@/lib/setup/schema";

import type { ZodSafeParseResult } from "zod";

import type { SetupChoices } from "@/lib/setup/schema";

const CHECKED_VALUE = "on";

export function parseSetupForm(form: FormData): ZodSafeParseResult<SetupChoices> {
  return setupFormSchema.safeParse({
    owner: form.get("owner"),
    name: form.get("name"),
    agents: form.getAll("agents"),
    scheduleKind: form.get("scheduleKind"),
    scheduleWeekday: form.get("scheduleWeekday"),
    modelProvider: form.get("modelProvider"),
    modelPreset: form.get("modelPreset"),
    budgetInDollars: form.get("budgetInDollars"),
    isTrialEnabled: form.get("isTrialEnabled") === CHECKED_VALUE,
    isStatisticsOptedIn: form.get("isStatisticsOptedIn") === CHECKED_VALUE,
  });
}
