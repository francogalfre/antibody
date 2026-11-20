import { bigint, pgTable } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { organizationReference } from "@antibody/database/schema/tenant";

export const installations = pgTable(
  "installations",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    githubInstallationId: bigint("github_installation_id", { mode: "number" }).notNull().unique(),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("installations", table.organizationId)],
);
