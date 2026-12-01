import { and, eq, isNull } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { decryptApiKey } from "@antibody/database/keys/decrypt";
import { encryptApiKey } from "@antibody/database/keys/encrypt";
import { apiKeys } from "@antibody/database/schema/keys";
import { repositories } from "@antibody/database/schema/repositories";

import { getDatabase } from "@/lib/database/database";
import { getKeyWrapper } from "@/lib/database/wrapper";
import { pickKeyRow } from "@/lib/keys/pick";

import type { KeyScope, ModelProvider, StoredKeySummary } from "@/lib/keys/schema";

export type KeyTarget = {
  organizationId: string;
  provider: ModelProvider;
  repositoryId: string | null;
};

export async function findRepositoryId(
  organizationId: string,
  owner: string,
  name: string,
): Promise<string | null> {
  const [repository] = await runWithinOrganization(
    getDatabase(),
    organizationId,
    async (transaction) =>
      transaction
        .select({ id: repositories.id })
        .from(repositories)
        .where(and(eq(repositories.owner, owner), eq(repositories.name, name))),
  );

  return repository?.id ?? null;
}

function buildScopeCondition(target: KeyTarget) {
  return and(
    eq(apiKeys.organizationId, target.organizationId),
    eq(apiKeys.provider, target.provider),
    target.repositoryId
      ? eq(apiKeys.repositoryId, target.repositoryId)
      : isNull(apiKeys.repositoryId),
  );
}

export async function saveApiKey(target: KeyTarget, plainApiKey: string): Promise<void> {
  const { organizationId, provider, repositoryId } = target;

  const encrypted = await encryptApiKey(
    {
      plainApiKey,
      context: { organizationId, provider, repositoryId },
    },
    getKeyWrapper(),
  );

  await runWithinOrganization(getDatabase(), organizationId, async (transaction) => {
    await transaction.delete(apiKeys).where(buildScopeCondition(target));
    await transaction
      .insert(apiKeys)
      .values({ organizationId, provider, repositoryId, ...encrypted });
  });
}

export async function deleteApiKey(target: KeyTarget): Promise<void> {
  await runWithinOrganization(getDatabase(), target.organizationId, async (transaction) => {
    await transaction.delete(apiKeys).where(buildScopeCondition(target));
  });
}

export async function listStoredKeys(
  organizationId: string,
  repositoryId: string | null = null,
): Promise<StoredKeySummary[]> {
  const rows = await runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction
      .select({
        provider: apiKeys.provider,
        lastFour: apiKeys.lastFour,
        repositoryId: apiKeys.repositoryId,
      })
      .from(apiKeys),
  );

  return rows
    .filter((row) => row.repositoryId === null || row.repositoryId === repositoryId)
    .map((row) => ({
      provider: row.provider,
      lastFour: row.lastFour,
      scope: (row.repositoryId === null ? "organization" : "repository") satisfies KeyScope,
    }));
}

export async function readPlainApiKey(target: KeyTarget): Promise<string | null> {
  const { organizationId, provider, repositoryId } = target;

  const rows = await runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction.select().from(apiKeys).where(eq(apiKeys.provider, provider)),
  );

  const encrypted = pickKeyRow(rows, repositoryId);

  if (!encrypted) {
    return null;
  }

  return decryptApiKey(
    {
      encrypted,
      context: { organizationId, provider, repositoryId: encrypted.repositoryId },
    },
    getKeyWrapper(),
  );
}
