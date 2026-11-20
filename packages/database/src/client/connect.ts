import { drizzle } from "drizzle-orm/postgres-js";
import postgres from "postgres";

import { readDatabaseEnvironment } from "@antibody/database/environment/read";

export function connectDatabase() {
  const connection = postgres(readDatabaseEnvironment().DATABASE_URL);

  return drizzle(connection);
}
