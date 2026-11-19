import type {
  DecryptCommand,
  DecryptCommandOutput,
  EncryptCommand,
  EncryptCommandOutput,
} from "@aws-sdk/client-kms";

export type KmsClient = {
  send(command: EncryptCommand): Promise<EncryptCommandOutput>;
  send(command: DecryptCommand): Promise<DecryptCommandOutput>;
};

export type EncryptionContext = {
  organizationId: string;
  provider: string;
};

export type WrappedDataKey = {
  wrappedDataKey: string;
  keyId: string;
};

export type KeyWrapper = {
  wrap(dataKey: Buffer, context: EncryptionContext): Promise<WrappedDataKey>;
  unwrap(wrapped: WrappedDataKey, context: EncryptionContext): Promise<Buffer>;
};

export type EncryptedApiKey = {
  ciphertext: string;
  wrappedDataKey: string;
  initializationVector: string;
  authenticationTag: string;
  keyId: string;
  lastFour: string;
};
