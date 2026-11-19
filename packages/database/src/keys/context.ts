import type { EncryptionContext } from "@antibody/database/keys/schema";

type KmsEncryptionContext = {
  organization_id: string;
  provider: string;
};

export function buildAssociatedData(context: EncryptionContext): string {
  return `${context.organizationId}:${context.provider}`;
}

export function buildKmsEncryptionContext(context: EncryptionContext): KmsEncryptionContext {
  return { organization_id: context.organizationId, provider: context.provider };
}
