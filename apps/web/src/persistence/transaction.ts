import type { PostgresJsQueryResultHKT } from "drizzle-orm/postgres-js";
import type { PgDatabase } from "drizzle-orm/pg-core";

export type Transaction = PgDatabase<PostgresJsQueryResultHKT, Record<string, never>>;
