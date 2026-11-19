import { sql } from "drizzle-orm";
import { timestamp, uuid } from "drizzle-orm/pg-core";

export function primaryId() {
  return uuid("id")
    .primaryKey()
    .default(sql`gen_random_uuid()`);
}

export function createdAt() {
  return timestamp("created_at", { withTimezone: true }).defaultNow().notNull();
}

export function timestampColumn(name: string) {
  return timestamp(name, { withTimezone: true });
}

export function updatedAt() {
  return timestamp("updated_at", { withTimezone: true }).defaultNow().notNull();
}
