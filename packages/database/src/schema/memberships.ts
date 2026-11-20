import { pgTable, text, unique } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { membershipRole } from "@antibody/database/schema/enums";
import { organizationReference } from "@antibody/database/schema/tenant";
import { users } from "@antibody/database/schema/users";

export const memberships = pgTable(
  "memberships",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    userId: text("user_id")
      .notNull()
      .references(() => users.id, { onDelete: "cascade" }),
    role: membershipRole("role").notNull().default("member"),
    createdAt: createdAt(),
  },
  (table) => [
    unique("memberships_organization_user_unique").on(table.organizationId, table.userId),
    isolateByOrganization("memberships", table.organizationId),
  ],
);
