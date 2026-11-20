import { pgTable, text } from "drizzle-orm/pg-core";

import { createdAt, timestampColumn, updatedAt } from "@antibody/database/schema/columns";
import { users } from "@antibody/database/schema/users";

export const sessions = pgTable("sessions", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => users.id, { onDelete: "cascade" }),
  token: text("token").notNull().unique(),
  expiresAt: timestampColumn("expires_at").notNull(),
  ipAddress: text("ip_address"),
  userAgent: text("user_agent"),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
});
