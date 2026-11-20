import { integer, pgTable, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId, timestampColumn } from "@antibody/database/schema/columns";
import { effect } from "@antibody/database/schema/enums";
import { pullRequests } from "@antibody/database/schema/pullrequests";
import { organizationReference } from "@antibody/database/schema/tenant";

export const measurements = pgTable(
  "measurements",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    pullRequestId: uuid("pull_request_id")
      .notNull()
      .unique()
      .references(() => pullRequests.id, { onDelete: "cascade" }),
    effect: effect("effect").notNull().default("pending"),
    findingsBeforeCount: integer("findings_before_count").notNull().default(0),
    findingsAfterCount: integer("findings_after_count").notNull().default(0),
    measuredAt: timestampColumn("measured_at"),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("measurements", table.organizationId)],
);
