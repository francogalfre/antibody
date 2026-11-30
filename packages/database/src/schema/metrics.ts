import { jsonb, numeric, pgTable, text } from "drizzle-orm/pg-core";

import { createdAt, primaryId } from "@antibody/database/schema/columns";

export const platformMetrics = pgTable("platform_metrics", {
  id: primaryId(),
  name: text("name").notNull(),
  value: numeric("value", { precision: 18, scale: 4, mode: "number" }).notNull(),
  dimensions: jsonb("dimensions").notNull().default({}),
  createdAt: createdAt(),
}).enableRLS();
