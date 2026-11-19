import { and, eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { decryptApiKey } from "@antibody/database/keys/decrypt";
import { encryptApiKey } from "@antibody/database/keys/encrypt";
import { apiKeys } from "@antibody/database/schema/keys";

import { getDatabase } from "@/persistence/database";
import { getKeyWrapper } from "@/persistence/wrapper";

import type { ModelProvider, StoredKeySummary } from "@/keys/schema";

function buildAssociatedData(organizationId: string, provider: ModelProvider): string {
  return `${organizationId}:${provider}`;
}

export async function saveApiKey(
  organizationId: string,
  provider: ModelProvider,
  plainApiKey: string,
): Promise<void> {
  const encrypted = await encryptApiKey(
    { plainApiKey, associatedData: buildAssociatedData(organizationId, provider) },
    getKeyWrapper(),
  );

  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .insert(apiKeys)
      .values({ organizationId, provider, ...encrypted })
      .onConflictDoUpdate({
        target: [apiKeys.organizationId, apiKeys.provider],
        set: { ...encrypted, createdAt: new Date() },
      });
  });
}

export async function deleteApiKey(organizationId: string, provider: ModelProvider): Promise<void> {
  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction
      .delete(apiKeys)
      .where(and(eq(apiKeys.organizationId, organizationId), eq(apiKeys.provider, provider)));
  });
}

export async function listStoredKeys(organizationId: string): Promise<StoredKeySummary[]> {
  return runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction.select({ provider: apiKeys.provider, lastFour: apiKeys.lastFour }).from(apiKeys),
  );
}

export async function readPlainApiKey(
  organizationId: string,
  provider: ModelProvider,
): Promise<string | null> {
  const [encrypted] = await runWithinOrganization(
    getDatabase(),
    organizationId,
    async (transaction) => transaction.select().from(apiKeys).where(eq(apiKeys.provider, provider)),
  );

  if (!encrypted) {
    return null;
  }

  return decryptApiKey(
    { encrypted, associatedData: buildAssociatedData(organizationId, provider) },
    getKeyWrapper(),
  );
}
