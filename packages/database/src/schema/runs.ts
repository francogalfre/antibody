import { integer, numeric, pgTable, text, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId, timestampColumn } from "@antibody/database/schema/columns";
import { runMode, runStatus } from "@antibody/database/schema/enums";
import { repositories } from "@antibody/database/schema/repositories";
import { organizationReference } from "@antibody/database/schema/tenant";

export const runs = pgTable(
  "runs",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    repositoryId: uuid("repository_id")
      .notNull()
      .references(() => repositories.id, { onDelete: "cascade" }),
    mode: runMode("mode").notNull(),
    status: runStatus("status").notNull().default("running"),
    startedAt: timestampColumn("started_at").notNull(),
    finishedAt: timestampColumn("finished_at"),
    pullRequestNumber: integer("pull_request_number"),
    pullRequestUrl: text("pull_request_url"),
    costInDollars: numeric("cost_in_dollars", { precision: 10, scale: 4, mode: "number" })
      .notNull()
      .default(0),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("runs", table.organizationId)],
);
