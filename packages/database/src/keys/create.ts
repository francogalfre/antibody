import { KMSClient } from "@aws-sdk/client-kms";

import { createAwsKeyWrapper } from "@antibody/database/keys/aws";
import { ENCODING } from "@antibody/database/keys/limits";
import { createLocalKeyWrapper } from "@antibody/database/keys/local";

import type { KeyWrapperEnvironment } from "@antibody/database/environment/schema";
import type { KeyWrapper } from "@antibody/database/keys/schema";

export class LocalWrapperInProductionError extends Error {}

export function createKeyWrapper(
  environment: KeyWrapperEnvironment,
  isProduction: boolean = process.env.NODE_ENV === "production",
): KeyWrapper {
  if (environment.KEY_WRAPPER === "aws") {
    const client = new KMSClient({ region: environment.AWS_REGION });

    return createAwsKeyWrapper(client, environment.AWS_KMS_KEY_ID);
  }

  if (isProduction) {
    throw new LocalWrapperInProductionError(
      "KEY_WRAPPER=local is refused in production: use KEY_WRAPPER=aws.",
    );
  }

  return createLocalKeyWrapper(Buffer.from(environment.LOCAL_ROOT_KEY, ENCODING));
}
