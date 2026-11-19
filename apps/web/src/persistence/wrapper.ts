import { readKeyWrapperEnvironment } from "@antibody/database/environment/read";
import { createKeyWrapper } from "@antibody/database/keys/create";

import type { KeyWrapper } from "@antibody/database/keys/schema";

let sharedWrapper: KeyWrapper | null = null;

export function getKeyWrapper(): KeyWrapper {
  sharedWrapper ??= createKeyWrapper(readKeyWrapperEnvironment());

  return sharedWrapper;
}
