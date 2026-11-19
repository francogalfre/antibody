import { KMSClient } from "@aws-sdk/client-kms";

import { createAwsKeyWrapper } from "@antibody/database/keys/aws";
import { ENCODING } from "@antibody/database/keys/limits";
import { createLocalKeyWrapper } from "@antibody/database/keys/local";

import type { KeyWrapperEnvironment } from "@antibody/database/environment/schema";
import type { KeyWrapper } from "@antibody/database/keys/schema";

export function createKeyWrapper(environment: KeyWrapperEnvironment): KeyWrapper {
  if (environment.KEY_WRAPPER === "local") {
    return createLocalKeyWrapper(Buffer.from(environment.LOCAL_ROOT_KEY, ENCODING));
  }

  const client = new KMSClient({ region: environment.AWS_REGION });

  return createAwsKeyWrapper(client, environment.AWS_KMS_KEY_ID);
}
