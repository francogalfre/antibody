import { sql } from "drizzle-orm";
import { char, pgTable, text, uniqueIndex, uuid } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { modelProvider } from "@antibody/database/schema/enums";
import { repositories } from "@antibody/database/schema/repositories";
import { organizationReference } from "@antibody/database/schema/tenant";

export const apiKeys = pgTable(
  "api_keys",
  {
    id: primaryId(),
    organizationId: organizationReference(),
    repositoryId: uuid("repository_id").references(() => repositories.id, { onDelete: "cascade" }),
    provider: modelProvider("provider").notNull(),
    lastFour: char("last_four", { length: 4 }).notNull(),
    ciphertext: text("ciphertext").notNull(),
    wrappedDataKey: text("wrapped_data_key").notNull(),
    initializationVector: text("initialization_vector").notNull(),
    authenticationTag: text("authentication_tag").notNull(),
    keyId: text("key_id").notNull(),
    createdAt: createdAt(),
  },
  (table) => [
    uniqueIndex("api_keys_organization_provider_unique")
      .on(table.organizationId, table.provider)
      .where(sql`${table.repositoryId} is null`),
    uniqueIndex("api_keys_repository_provider_unique")
      .on(table.repositoryId, table.provider)
      .where(sql`${table.repositoryId} is not null`),
    isolateByOrganization("api_keys", table.organizationId),
  ],
);
