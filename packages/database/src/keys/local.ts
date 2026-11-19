import { createCipheriv, createDecipheriv, randomBytes } from "node:crypto";

import {
  AUTHENTICATION_TAG_LENGTH_IN_BYTES,
  CIPHER_ALGORITHM,
  ENCODING,
  INITIALIZATION_VECTOR_LENGTH_IN_BYTES,
  LOCAL_KEY_ID,
} from "@antibody/database/keys/limits";

import type { KeyWrapper, WrappedDataKey } from "@antibody/database/keys/schema";

function wrapWithRootKey(rootKey: Buffer, dataKey: Buffer): WrappedDataKey {
  const initializationVector = randomBytes(INITIALIZATION_VECTOR_LENGTH_IN_BYTES);
  const cipher = createCipheriv(CIPHER_ALGORITHM, rootKey, initializationVector);

  const encrypted = Buffer.concat([cipher.update(dataKey), cipher.final()]);
  const packed = Buffer.concat([initializationVector, cipher.getAuthTag(), encrypted]);

  return { wrappedDataKey: packed.toString(ENCODING), keyId: LOCAL_KEY_ID };
}

function unwrapWithRootKey(rootKey: Buffer, wrapped: WrappedDataKey): Buffer {
  const packed = Buffer.from(wrapped.wrappedDataKey, ENCODING);
  const tagStart = INITIALIZATION_VECTOR_LENGTH_IN_BYTES;
  const encryptedStart = tagStart + AUTHENTICATION_TAG_LENGTH_IN_BYTES;

  const decipher = createDecipheriv(CIPHER_ALGORITHM, rootKey, packed.subarray(0, tagStart));
  decipher.setAuthTag(packed.subarray(tagStart, encryptedStart));

  return Buffer.concat([decipher.update(packed.subarray(encryptedStart)), decipher.final()]);
}

export function createLocalKeyWrapper(rootKey: Buffer): KeyWrapper {
  return {
    wrap: async (dataKey) => wrapWithRootKey(rootKey, dataKey),
    unwrap: async (wrapped) => unwrapWithRootKey(rootKey, wrapped),
  };
}
