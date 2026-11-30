import { pgTable, text, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { runs } from "@antibody/database/schema/runs";
import { organizationReference } from "@antibody/database/schema/tenant";

export const runFeedback = pgTable(
  "run_feedback",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    runId: uuid("run_id")
      .notNull()
      .references(() => runs.id, { onDelete: "cascade" }),
    message: text("message").notNull(),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("run_feedback", table.organizationId)],
).enableRLS();
