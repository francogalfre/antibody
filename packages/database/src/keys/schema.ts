export type EncryptionContext = {
  organizationId: string;
  provider: string;
  repositoryId?: string | null;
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
