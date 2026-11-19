import { createDecipheriv } from "node:crypto";

import { CIPHER_ALGORITHM, ENCODING } from "@antibody/database/keys/limits";

import type { EncryptedApiKey, KeyWrapper } from "@antibody/database/keys/schema";

export type DecryptRequest = {
  encrypted: EncryptedApiKey;
  associatedData: string;
};

export async function decryptApiKey(request: DecryptRequest, wrapper: KeyWrapper): Promise<string> {
  const { encrypted } = request;

  const dataKey = await wrapper.unwrap({
    wrappedDataKey: encrypted.wrappedDataKey,
    keyId: encrypted.keyId,
  });

  const decipher = createDecipheriv(
    CIPHER_ALGORITHM,
    dataKey,
    Buffer.from(encrypted.initializationVector, ENCODING),
  );
  decipher.setAAD(Buffer.from(request.associatedData));
  decipher.setAuthTag(Buffer.from(encrypted.authenticationTag, ENCODING));

  const plain = Buffer.concat([
    decipher.update(Buffer.from(encrypted.ciphertext, ENCODING)),
    decipher.final(),
  ]);
  dataKey.fill(0);

  return plain.toString("utf8");
}
