import { integer, pgTable, text, unique, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId, timestampColumn } from "@antibody/database/schema/columns";
import { pullRequestState, riskTier, runMode, rung } from "@antibody/database/schema/enums";
import { problems } from "@antibody/database/schema/problems";
import { repositories } from "@antibody/database/schema/repositories";
import { organizationReference } from "@antibody/database/schema/tenant";

export const pullRequests = pgTable(
  "pull_requests",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    repositoryId: uuid("repository_id")
      .notNull()
      .references(() => repositories.id, { onDelete: "cascade" }),
    problemId: uuid("problem_id").references(() => problems.id, { onDelete: "set null" }),
    number: integer("number").notNull(),
    url: text("url").notNull(),
    title: text("title"),
    branch: text("branch"),
    mode: runMode("mode"),
    rung: rung("rung").notNull(),
    riskTier: riskTier("risk_tier").notNull(),
    state: pullRequestState("state").notNull().default("open"),
    mergedAt: timestampColumn("merged_at"),
    closedAt: timestampColumn("closed_at"),
    syncedAt: timestampColumn("synced_at"),
    createdAt: createdAt(),
  },
  (table) => [
    unique("pull_requests_repository_number_unique").on(table.repositoryId, table.number),
    isolateByOrganization("pull_requests", table.organizationId),
  ],
);
