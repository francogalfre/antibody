import { describe, expect, test } from "bun:test";
import { EncryptCommand } from "@aws-sdk/client-kms";

import { createAwsKeyWrapper } from "@antibody/database/keys/aws";
import { createKeyWrapper, LocalWrapperInProductionError } from "@antibody/database/keys/create";

import type {
  DecryptCommand,
  DecryptCommandOutput,
  EncryptCommandOutput,
} from "@aws-sdk/client-kms";

import type { KeyWrapperEnvironment } from "@antibody/database/environment/schema";
import type { KmsClient } from "@antibody/database/keys/schema";

const CONTEXT = { organizationId: "organization-a", provider: "openrouter" };
const EXPECTED_KMS_CONTEXT = { organization_id: "organization-a", provider: "openrouter" };
const DATA_KEY = Buffer.from("data-key-bytes");
const KEY_ID = "arn:key";
const LOCAL_ENVIRONMENT: KeyWrapperEnvironment = {
  KEY_WRAPPER: "local",
  LOCAL_ROOT_KEY: Buffer.alloc(32, 1).toString("base64"),
};

class FakeKmsClient implements KmsClient {
  readonly encryptContexts: (Record<string, string> | undefined)[] = [];
  readonly decryptContexts: (Record<string, string> | undefined)[] = [];

  send(command: EncryptCommand): Promise<EncryptCommandOutput>;
  send(command: DecryptCommand): Promise<DecryptCommandOutput>;
  async send(command: EncryptCommand | DecryptCommand) {
    if (command instanceof EncryptCommand) {
      this.encryptContexts.push(command.input.EncryptionContext);

      return { $metadata: {}, CiphertextBlob: new Uint8Array(DATA_KEY), KeyId: KEY_ID };
    }

    this.decryptContexts.push(command.input.EncryptionContext);

    return { $metadata: {}, Plaintext: new Uint8Array(DATA_KEY), KeyId: KEY_ID };
  }
}

describe("aws key wrapper", () => {
  test("wrapping sends the encryption context to KMS", async () => {
    const client = new FakeKmsClient();

    await createAwsKeyWrapper(client, KEY_ID).wrap(DATA_KEY, CONTEXT);

    expect(client.encryptContexts).toEqual([EXPECTED_KMS_CONTEXT]);
  });

  test("unwrapping sends the encryption context to KMS", async () => {
    const client = new FakeKmsClient();

    await createAwsKeyWrapper(client, KEY_ID).unwrap(
      { wrappedDataKey: "AAAA", keyId: KEY_ID },
      CONTEXT,
    );

    expect(client.decryptContexts).toEqual([EXPECTED_KMS_CONTEXT]);
  });
});

describe("key wrapper selection", () => {
  test("the local wrapper is refused in production", () => {
    expect(() => createKeyWrapper(LOCAL_ENVIRONMENT, true)).toThrow(LocalWrapperInProductionError);
  });

  test("the local wrapper is allowed outside production", () => {
    expect(() => createKeyWrapper(LOCAL_ENVIRONMENT, false)).not.toThrow();
  });
});
