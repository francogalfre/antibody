import { DecryptCommand, EncryptCommand } from "@aws-sdk/client-kms";

import { buildKmsEncryptionContext } from "@antibody/database/keys/context";
import { ENCODING } from "@antibody/database/keys/limits";

import type {
  EncryptionContext,
  KeyWrapper,
  KmsClient,
  WrappedDataKey,
} from "@antibody/database/keys/schema";

async function wrapWithKms(
  client: KmsClient,
  keyId: string,
  dataKey: Buffer,
  context: EncryptionContext,
): Promise<WrappedDataKey> {
  const response = await client.send(
    new EncryptCommand({
      KeyId: keyId,
      Plaintext: dataKey,
      EncryptionContext: buildKmsEncryptionContext(context),
    }),
  );

  if (!response.CiphertextBlob || !response.KeyId) {
    throw new Error("KMS returned no ciphertext when wrapping a data key");
  }

  return {
    wrappedDataKey: Buffer.from(response.CiphertextBlob).toString(ENCODING),
    keyId: response.KeyId,
  };
}

async function unwrapWithKms(
  client: KmsClient,
  wrapped: WrappedDataKey,
  context: EncryptionContext,
): Promise<Buffer> {
  const response = await client.send(
    new DecryptCommand({
      KeyId: wrapped.keyId,
      CiphertextBlob: Buffer.from(wrapped.wrappedDataKey, ENCODING),
      EncryptionContext: buildKmsEncryptionContext(context),
    }),
  );

  if (!response.Plaintext) {
    throw new Error("KMS returned no plaintext when unwrapping a data key");
  }

  return Buffer.from(response.Plaintext);
}

export function createAwsKeyWrapper(client: KmsClient, keyId: string): KeyWrapper {
  return {
    wrap: (dataKey, context) => wrapWithKms(client, keyId, dataKey, context),
    unwrap: (wrapped, context) => unwrapWithKms(client, wrapped, context),
  };
}
