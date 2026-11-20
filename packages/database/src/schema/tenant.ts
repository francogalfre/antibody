import { uuid } from "drizzle-orm/pg-core";

import { organizations } from "@antibody/database/schema/organizations";

export function organizationReference() {
  return uuid("organization_id")
    .notNull()
    .references(() => organizations.id, { onDelete: "cascade" });
}
