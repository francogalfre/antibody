import { runWithinOrganization } from "@antibody/database/client/organization";
import { settings } from "@antibody/database/schema/settings";

import { getDatabase } from "@/persistence/database";

import type { SetupChoices } from "@/setup/schema";

export async function saveSettings(organizationId: string, choices: SetupChoices): Promise<void> {
  const values = {
    frequencyInDays: choices.frequencyInDays,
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
