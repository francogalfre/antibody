import { bigint, integer, jsonb, pgTable, text, unique, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { installations } from "@antibody/database/schema/installations";
import { organizationReference } from "@antibody/database/schema/tenant";

import type { AuditSchema } from "@antibody/contracts/audit";

export type StoredDetectedTools = AuditSchema["detected_tools"];

export const repositories = pgTable(
  "repositories",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    installationId: uuid("installation_id")
      .notNull()
      .references(() => installations.id, { onDelete: "cascade" }),
    githubId: bigint("github_id", { mode: "number" }).notNull(),
    owner: text("owner").notNull(),
    name: text("name").notNull(),
    defaultBranch: text("default_branch").notNull().default("main"),
    detectedTools: jsonb("detected_tools").$type<StoredDetectedTools>().notNull().default([]),
    auditScore: integer("audit_score"),
    createdAt: createdAt(),
  },
  (table) => [
    unique("repositories_organization_github_unique").on(table.organizationId, table.githubId),
    isolateByOrganization("repositories", table.organizationId),
  ],
);
