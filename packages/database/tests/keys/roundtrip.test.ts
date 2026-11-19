import { randomBytes } from "node:crypto";

import { describe, expect, test } from "bun:test";

import { decryptApiKey } from "@antibody/database/keys/decrypt";
import { encryptApiKey } from "@antibody/database/keys/encrypt";
import { ENCODING } from "@antibody/database/keys/limits";
import { createLocalKeyWrapper } from "@antibody/database/keys/local";

const PLAIN_API_KEY = "sk-or-v1-abcdef0123456789wxyz";
const ASSOCIATED_DATA = "organization-a:openrouter";

function createWrapper() {
  return createLocalKeyWrapper(randomBytes(32));
}

describe("api key envelope encryption", () => {
  test("a key survives a round trip", async () => {
    const wrapper = createWrapper();

    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA },
      wrapper,
    );
    const decrypted = await decryptApiKey({ encrypted, associatedData: ASSOCIATED_DATA }, wrapper);

    expect(decrypted).toBe(PLAIN_API_KEY);
  });

  test("only the last four characters are readable", async () => {
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA },
      createWrapper(),
    );

    expect(encrypted.lastFour).toBe("wxyz");
    expect(JSON.stringify(encrypted)).not.toContain(PLAIN_API_KEY);
  });

  test("each key gets a fresh data key", async () => {
    const wrapper = createWrapper();
    const request = { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA };

    const first = await encryptApiKey(request, wrapper);
    const second = await encryptApiKey(request, wrapper);

    expect(first.wrappedDataKey).not.toBe(second.wrappedDataKey);
    expect(first.ciphertext).not.toBe(second.ciphertext);
  });

  test("a tampered ciphertext fails", async () => {
    const wrapper = createWrapper();
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA },
      wrapper,
    );

    const bytes = Buffer.from(encrypted.ciphertext, ENCODING);
    bytes[0] = (bytes[0] ?? 0) ^ 1;
    const tampered = { ...encrypted, ciphertext: bytes.toString(ENCODING) };

    await expect(
      decryptApiKey({ encrypted: tampered, associatedData: ASSOCIATED_DATA }, wrapper),
    ).rejects.toThrow();
  });

  test("a key moved to another organization fails", async () => {
    const wrapper = createWrapper();
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA },
      wrapper,
    );

    await expect(
      decryptApiKey({ encrypted, associatedData: "organization-b:openrouter" }, wrapper),
    ).rejects.toThrow();
  });

  test("a different root key cannot unwrap the data key", async () => {
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, associatedData: ASSOCIATED_DATA },
      createWrapper(),
    );

    await expect(
      decryptApiKey({ encrypted, associatedData: ASSOCIATED_DATA }, createWrapper()),
    ).rejects.toThrow();
  });
});
