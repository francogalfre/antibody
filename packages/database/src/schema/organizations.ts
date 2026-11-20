import { bigint, pgTable, text } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";

export const organizations = pgTable(
  "organizations",
  {
    id: primaryId(),
    githubAccountId: bigint("github_account_id", { mode: "number" }).notNull().unique(),
    githubLogin: text("github_login").notNull(),
    createdAt: createdAt(),
  },
  (table) => [isolateByOrganization("organizations", table.id)],
);
