import { char, pgTable, text, unique } from "drizzle-orm/pg-core";

import { isolateByOrganization } from "@antibody/database/policies/isolation";
import { createdAt, primaryId } from "@antibody/database/schema/columns";
import { modelProvider } from "@antibody/database/schema/enums";
import { organizationReference } from "@antibody/database/schema/tenant";

export const apiKeys = pgTable(
  "api_keys",
  {
    id: primaryId(),
    organizationId: organizationReference(),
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
    unique("api_keys_organization_provider_unique").on(table.organizationId, table.provider),
    isolateByOrganization("api_keys", table.organizationId),
  ],
);
