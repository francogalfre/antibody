import { sql } from "drizzle-orm";
import { pgPolicy } from "drizzle-orm/pg-core";

import type { SQL, SQLWrapper } from "drizzle-orm";
import type { PgPolicy } from "drizzle-orm/pg-core";

export const ORGANIZATION_SETTING_NAME = "app.organization_id";

export const currentOrganizationId: SQL = sql`nullif(current_setting('${sql.raw(ORGANIZATION_SETTING_NAME)}', true), '')::uuid`;

export function isolateByOrganization(tableName: string, ownerColumn: SQLWrapper): PgPolicy {
  const condition = sql`${ownerColumn} = ${currentOrganizationId}`;

  return pgPolicy(`${tableName}_isolation`, {
    as: "permissive",
    for: "all",
    using: condition,
    withCheck: condition,
  });
}
