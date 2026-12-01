import { randomBytes } from "node:crypto";

import { describe, expect, test } from "bun:test";

import { decryptApiKey } from "@antibody/database/keys/decrypt";
import { encryptApiKey } from "@antibody/database/keys/encrypt";
import { createRootKeyWrapper } from "@antibody/database/keys/root";

const PLAIN_API_KEY = "sk-or-v1-abcdef0123456789wxyz";
const ORGANIZATION_CONTEXT = { organizationId: "organization-a", provider: "openrouter" };
const REPOSITORY_CONTEXT = { ...ORGANIZATION_CONTEXT, repositoryId: "repository-a" };

describe("repository scoped key encryption", () => {
  test("a repository key survives a round trip with its own context", async () => {
    const wrapper = createRootKeyWrapper(randomBytes(32));
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, context: REPOSITORY_CONTEXT },
      wrapper,
    );

    const decrypted = await decryptApiKey({ encrypted, context: REPOSITORY_CONTEXT }, wrapper);

    expect(decrypted).toBe(PLAIN_API_KEY);
  });

  test("a repository key cannot be read as an organization key", async () => {
    const wrapper = createRootKeyWrapper(randomBytes(32));
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, context: REPOSITORY_CONTEXT },
      wrapper,
    );

    expect(decryptApiKey({ encrypted, context: ORGANIZATION_CONTEXT }, wrapper)).rejects.toThrow();
  });

  test("a repository key cannot be moved to another repository", async () => {
    const wrapper = createRootKeyWrapper(randomBytes(32));
    const encrypted = await encryptApiKey(
      { plainApiKey: PLAIN_API_KEY, context: REPOSITORY_CONTEXT },
      wrapper,
    );
    const other = { ...REPOSITORY_CONTEXT, repositoryId: "repository-b" };

    expect(decryptApiKey({ encrypted, context: other }, wrapper)).rejects.toThrow();
  });
});
