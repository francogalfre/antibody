import { DecryptCommand, EncryptCommand } from "@aws-sdk/client-kms";

import { ENCODING } from "@antibody/database/keys/limits";

import type { KMSClient } from "@aws-sdk/client-kms";

import type { KeyWrapper } from "@antibody/database/keys/schema";

export function createAwsKeyWrapper(client: KMSClient, keyId: string): KeyWrapper {
  return {
    wrap: async (dataKey) => {
      const response = await client.send(new EncryptCommand({ KeyId: keyId, Plaintext: dataKey }));

      if (!response.CiphertextBlob || !response.KeyId) {
        throw new Error("KMS returned no ciphertext when wrapping a data key");
      }

      return {
        wrappedDataKey: Buffer.from(response.CiphertextBlob).toString(ENCODING),
        keyId: response.KeyId,
      };
    },
    unwrap: async (wrapped) => {
      const response = await client.send(
        new DecryptCommand({
          KeyId: wrapped.keyId,
          CiphertextBlob: Buffer.from(wrapped.wrappedDataKey, ENCODING),
        }),
      );

      if (!response.Plaintext) {
        throw new Error("KMS returned no plaintext when unwrapping a data key");
      }

      return Buffer.from(response.Plaintext);
    },
  };
}
