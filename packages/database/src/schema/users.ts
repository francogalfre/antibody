import { pgTable, text } from "drizzle-orm/pg-core";

import { createdAt } from "@antibody/database/schema/columns";

export const users = pgTable("users", {
  id: text("id").primaryKey(),
  githubLogin: text("github_login").notNull().unique(),
  email: text("email"),
  name: text("name"),
  createdAt: createdAt(),
});
