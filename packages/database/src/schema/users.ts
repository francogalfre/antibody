import { boolean, pgTable, text } from "drizzle-orm/pg-core";

import { createdAt, updatedAt } from "@antibody/database/schema/columns";

export const users = pgTable("users", {
  id: text("id").primaryKey(),
  githubLogin: text("github_login").notNull().unique(),
  email: text("email"),
  name: text("name"),
  emailVerified: boolean("email_verified").notNull().default(false),
  image: text("image"),
  createdAt: createdAt(),
  updatedAt: updatedAt(),
});
