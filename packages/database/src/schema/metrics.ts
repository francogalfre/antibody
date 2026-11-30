import { date, jsonb, numeric, pgTable, text, unique } from "drizzle-orm/pg-core";

import { createdAt, primaryId } from "@antibody/database/schema/columns";

export const platformMetrics = pgTable(
  "platform_metrics",
  {
    id: primaryId(),
    metric: text("metric").notNull(),
    periodDay: date("period_day", { mode: "string" }).notNull(),
    value: numeric("value", { precision: 18, scale: 4, mode: "number" }).notNull(),
    dimensions: jsonb("dimensions").notNull().default({}),
    createdAt: createdAt(),
  },
  (table) => [
    unique("platform_metrics_unique").on(table.metric, table.periodDay, table.dimensions),
  ],
).enableRLS();
