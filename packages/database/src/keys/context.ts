import type { EncryptionContext } from "@antibody/database/keys/schema";

export function buildAssociatedData(context: EncryptionContext): string {
  const base = `${context.organizationId}:${context.provider}`;

  return context.repositoryId ? `${base}:${context.repositoryId}` : base;
}
