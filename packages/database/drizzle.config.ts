import { defineConfig } from "drizzle-kit";

import { readDatabaseEnvironment } from "@antibody/database/environment/read";

export default defineConfig({
  schema: "./src/schema",
  out: "./migrations",
  dialect: "postgresql",
  dbCredentials: {
    url: readDatabaseEnvironment().DATABASE_URL,
  },
});
