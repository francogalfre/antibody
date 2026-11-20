import { connectDatabase } from "@antibody/database/client/connect";

export type Database = ReturnType<typeof connectDatabase>;

let sharedDatabase: Database | null = null;

export function getDatabase(): Database {
  sharedDatabase ??= connectDatabase();

  return sharedDatabase;
}
