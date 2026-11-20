import { boolean, integer, pgTable } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId, timestampColumn } from "@antibody/database/schema/columns";
import { modelPreset, modelProvider, supportedAgent } from "@antibody/database/schema/enums";
import { organizationReference } from "@antibody/database/schema/tenant";

export const settings = pgTable(
  "settings",
  {
    id: primaryId(),
    organizationId: organizationReference().unique(),
    frequencyInDays: integer("frequency_in_days").notNull().default(3),
    modelPreset: modelPreset("model_preset").notNull().default("balanced"),
    modelProvider: modelProvider("model_provider").notNull().default("openrouter"),
    isTrialEnabled: boolean("is_trial_enabled").notNull().default(false),
    supportedAgents: supportedAgent("supported_agents").array().notNull().default(["claude_code"]),
    isStatisticsOptedIn: boolean("is_statistics_opted_in").notNull().default(false),
    statisticsOptInChangedAt: timestampColumn("statistics_opt_in_changed_at"),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("settings", table.organizationId)],
);
