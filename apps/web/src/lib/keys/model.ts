import { eq } from "drizzle-orm";

import { runWithinOrganization } from "@antibody/database/client/organization";
import { settings } from "@antibody/database/schema/settings";

import { getDatabase } from "@/lib/database/database";

import type { ModelProvider } from "@/lib/keys/schema";

const DEFAULT_PROVIDER: ModelProvider = "openrouter";

export async function readModelProvider(organizationId: string): Promise<ModelProvider> {
  const [row] = await runWithinOrganization(getDatabase(), organizationId, async (transaction) =>
    transaction
      .select({ provider: settings.modelProvider })
      .from(settings)
      .where(eq(settings.organizationId, organizationId)),
  );

  return row?.provider ?? DEFAULT_PROVIDER;
}
