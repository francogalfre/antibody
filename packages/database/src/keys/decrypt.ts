import { createDecipheriv } from "node:crypto";

import { buildAssociatedData } from "@antibody/database/keys/context";
import { CIPHER_ALGORITHM, ENCODING } from "@antibody/database/keys/limits";

import type {
  EncryptedApiKey,
  EncryptionContext,
  KeyWrapper,
} from "@antibody/database/keys/schema";

export type DecryptRequest = {
  encrypted: EncryptedApiKey;
  context: EncryptionContext;
};

export async function decryptApiKey(request: DecryptRequest, wrapper: KeyWrapper): Promise<string> {
  const { encrypted } = request;

  const dataKey = await wrapper.unwrap(
    { wrappedDataKey: encrypted.wrappedDataKey, keyId: encrypted.keyId },
    request.context,
  );

  const decipher = createDecipheriv(
    CIPHER_ALGORITHM,
    dataKey,
    Buffer.from(encrypted.initializationVector, ENCODING),
  );
  decipher.setAAD(Buffer.from(buildAssociatedData(request.context)));
  decipher.setAuthTag(Buffer.from(encrypted.authenticationTag, ENCODING));

  const plain = Buffer.concat([
    decipher.update(Buffer.from(encrypted.ciphertext, ENCODING)),
    decipher.final(),
  ]);
  dataKey.fill(0);

  return plain.toString("utf8");
}
