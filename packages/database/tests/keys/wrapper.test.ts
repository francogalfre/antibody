import { describe, expect, test } from "bun:test";
import { randomBytes } from "node:crypto";

import { createKeyWrapper } from "@antibody/database/keys/create";

import type { KeyWrapperEnvironment } from "@antibody/database/environment/schema";

const CONTEXT = { organizationId: "organization-a", provider: "openrouter" };
const DATA_KEY = Buffer.from("data-key-bytes");

function buildEnvironment(): KeyWrapperEnvironment {
  return { ANTIBODY_ROOT_KEY: randomBytes(32).toString("base64") };
}

describe("root key wrapper", () => {
  test("a wrapped data key unwraps to the same bytes", async () => {
    const wrapper = createKeyWrapper(buildEnvironment());

    const wrapped = await wrapper.wrap(DATA_KEY, CONTEXT);

    expect(await wrapper.unwrap(wrapped, CONTEXT)).toEqual(DATA_KEY);
  });

  test("another root key cannot unwrap it", async () => {
    const wrapped = await createKeyWrapper(buildEnvironment()).wrap(DATA_KEY, CONTEXT);

    const otherWrapper = createKeyWrapper(buildEnvironment());

    expect(otherWrapper.unwrap(wrapped, CONTEXT)).rejects.toThrow();
  });
});
