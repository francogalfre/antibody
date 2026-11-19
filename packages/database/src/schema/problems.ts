import { integer, pgTable, text, unique, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId, timestampColumn } from "@antibody/database/schema/columns";
import { problemStatus } from "@antibody/database/schema/enums";
import { repositories } from "@antibody/database/schema/repositories";
import { organizationReference } from "@antibody/database/schema/tenant";

export const problems = pgTable(
  "problems",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    repositoryId: uuid("repository_id")
      .notNull()
      .references(() => repositories.id, { onDelete: "cascade" }),
    fingerprint: text("fingerprint").notNull(),
    label: text("label").notNull(),
    status: problemStatus("status").notNull().default("active"),
    findingsCount: integer("findings_count").notNull().default(0),
    pullRequestCount: integer("pull_request_count").notNull().default(0),
    firstSeenAt: timestampColumn("first_seen_at").notNull(),
    lastSeenAt: timestampColumn("last_seen_at").notNull(),
    createdAt: createdAt(),
  },
  (table) => [
    unique("problems_repository_fingerprint_unique").on(table.repositoryId, table.fingerprint),
    isolateByOrganization("problems", table.organizationId),
  ],
);
