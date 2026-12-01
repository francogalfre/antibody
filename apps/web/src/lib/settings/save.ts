import { runWithinOrganization } from "@antibody/database/client/organization";
import { settings } from "@antibody/database/schema/settings";

import { getDatabase } from "@/lib/database/database";
import { deriveFrequencyInDays } from "@/lib/schedule/frequency";

import type { SetupChoices } from "@/lib/setup/schema";

export async function saveSettings(organizationId: string, choices: SetupChoices): Promise<void> {
  const values = {
    frequencyInDays: deriveFrequencyInDays(choices.scheduleKind),
    modelPreset: choices.modelPreset,
    modelProvider: choices.modelProvider,
    isTrialEnabled: choices.isTrialEnabled,
    supportedAgents: choices.agents,
    isStatisticsOptedIn: choices.isStatisticsOptedIn,
    statisticsOptInChangedAt: new Date(),
  };

  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .insert(settings)
      .values({ organizationId, ...values })
      .onConflictDoUpdate({ target: settings.organizationId, set: values });
  });
}
