import type { EncryptionContext } from "@antibody/database/keys/schema";

export function buildAssociatedData(context: EncryptionContext): string {
  return `${context.organizationId}:${context.provider}`;
}
