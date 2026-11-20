import { sql } from "drizzle-orm";

import { ORGANIZATION_SETTING_NAME } from "@antibody/database/policies/isolation";

import type { PgDatabase, PgQueryResultHKT } from "drizzle-orm/pg-core";

type OrganizationDatabase<TQueryResult extends PgQueryResultHKT> = PgDatabase<
  TQueryResult,
  Record<string, never>
>;

export async function runWithinOrganization<TQueryResult extends PgQueryResultHKT, TOutput>(
  database: OrganizationDatabase<TQueryResult>,
  organizationId: string,
  callback: (transaction: OrganizationDatabase<TQueryResult>) => Promise<TOutput>,
): Promise<TOutput> {
  return database.transaction(async (transaction) => {
    await transaction.execute(
      sql`select set_config(${ORGANIZATION_SETTING_NAME}, ${organizationId}, true)`,
    );

    return callback(transaction);
  });
}
