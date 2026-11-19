import { createCipheriv, randomBytes } from "node:crypto";

import { buildAssociatedData } from "@antibody/database/keys/context";
import {
  CIPHER_ALGORITHM,
  DATA_KEY_LENGTH_IN_BYTES,
  ENCODING,
  INITIALIZATION_VECTOR_LENGTH_IN_BYTES,
  LAST_CHARACTERS_SHOWN,
} from "@antibody/database/keys/limits";

import type {
  EncryptedApiKey,
  EncryptionContext,
  KeyWrapper,
} from "@antibody/database/keys/schema";

export type EncryptRequest = {
  plainApiKey: string;
  context: EncryptionContext;
};

export async function encryptApiKey(
  request: EncryptRequest,
  wrapper: KeyWrapper,
): Promise<EncryptedApiKey> {
  const dataKey = randomBytes(DATA_KEY_LENGTH_IN_BYTES);
  const initializationVector = randomBytes(INITIALIZATION_VECTOR_LENGTH_IN_BYTES);

  const cipher = createCipheriv(CIPHER_ALGORITHM, dataKey, initializationVector);
  cipher.setAAD(Buffer.from(buildAssociatedData(request.context)));

  const ciphertext = Buffer.concat([cipher.update(request.plainApiKey, "utf8"), cipher.final()]);
  const authenticationTag = cipher.getAuthTag();

  const wrapped = await wrapper.wrap(dataKey, request.context);
  dataKey.fill(0);

  return {
    ciphertext: ciphertext.toString(ENCODING),
    wrappedDataKey: wrapped.wrappedDataKey,
    initializationVector: initializationVector.toString(ENCODING),
    authenticationTag: authenticationTag.toString(ENCODING),
    keyId: wrapped.keyId,
    lastFour: request.plainApiKey.slice(-LAST_CHARACTERS_SHOWN),
  };
}
