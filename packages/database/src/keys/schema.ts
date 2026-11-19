export type WrappedDataKey = {
  wrappedDataKey: string;
  keyId: string;
};

export type KeyWrapper = {
  wrap(dataKey: Buffer): Promise<WrappedDataKey>;
  unwrap(wrapped: WrappedDataKey): Promise<Buffer>;
};

export type EncryptedApiKey = {
  ciphertext: string;
  wrappedDataKey: string;
  initializationVector: string;
  authenticationTag: string;
  keyId: string;
  lastFour: string;
};
