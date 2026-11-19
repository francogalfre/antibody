import { pgTable, text } from "drizzle-orm/pg-core";

import { createdAt, timestampColumn, updatedAt } from "@antibody/database/schema/columns";

export const verifications = pgTable("verifications", {
  id: text("id").primaryKey(),
  identifier: text("identifier").notNull(),
  value: text("value").notNull(),
  expiresAt: timestampColumn("expires_at").notNull(),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
});
