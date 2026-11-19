import { PGlite } from "@electric-sql/pglite";
import { vector } from "@electric-sql/pglite-pgvector";
import { drizzle } from "drizzle-orm/pglite";
import { migrate } from "drizzle-orm/pglite/migrator";

export const APPLICATION_ROLE = "antibody_application";

const MIGRATIONS_FOLDER = "./migrations";

const GRANT_STATEMENTS = [
  `CREATE ROLE ${APPLICATION_ROLE} NOLOGIN`,
  `GRANT USAGE ON SCHEMA public TO ${APPLICATION_ROLE}`,
  `GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ${APPLICATION_ROLE}`,
];

export async function createMigratedDatabase() {
  const client = new PGlite({ extensions: { vector } });
  const database = drizzle(client);

  await migrate(database, { migrationsFolder: MIGRATIONS_FOLDER });

  await client.exec(GRANT_STATEMENTS.join(";"));

  return { client, database };
}
