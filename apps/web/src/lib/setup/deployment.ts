import { readEnvironment } from "@/lib/environment/read";
import { FormFailureError } from "@/lib/forms/failure";

import type { SetupDeployment } from "@/lib/setup/schema";

const SECURE_PROTOCOL = "https:";

export const INSECURE_DEPLOYMENT_MESSAGE =
  "Antibody is not deployed on an https address yet, so a setup pull request would point the workflow at a URL that cannot work. Set ANTIBODY_PUBLIC_URL to the https address of this app and try again.";

export function resolveApiUrl(publicUrl: string): string {
  const url = URL.parse(publicUrl);

  if (!url || url.protocol !== SECURE_PROTOCOL) {
    throw new FormFailureError(INSECURE_DEPLOYMENT_MESSAGE);
  }

  return url.origin;
}

export function readSetupDeployment(): SetupDeployment {
  const environment = readEnvironment();

  return {
    actionReference: environment.ANTIBODY_ACTION_REFERENCE,
    apiUrl: resolveApiUrl(environment.ANTIBODY_PUBLIC_URL),
  };
}
