import { fileURLToPath } from "node:url";

import type { NextConfig } from "next";

const REPOSITORY_ROOT = fileURLToPath(new URL("../../", import.meta.url));

const nextConfiguration: NextConfig = {
  transpilePackages: ["@antibody/database", "@antibody/contracts"],
  serverExternalPackages: ["postgres", "@aws-sdk/client-kms"],
  outputFileTracingRoot: REPOSITORY_ROOT,
  outputFileTracingIncludes: {
    "/repositories/[owner]/[name]/setup": ["./apps/action/template/*.yml"],
  },
};

export default nextConfiguration;
