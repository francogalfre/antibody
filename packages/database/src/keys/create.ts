import { ENCODING } from "@antibody/database/keys/limits";
import { createRootKeyWrapper } from "@antibody/database/keys/root";

import type { KeyWrapperEnvironment } from "@antibody/database/environment/schema";
import type { KeyWrapper } from "@antibody/database/keys/schema";

export function createKeyWrapper(environment: KeyWrapperEnvironment): KeyWrapper {
  return createRootKeyWrapper(Buffer.from(environment.ANTIBODY_ROOT_KEY, ENCODING));
}
