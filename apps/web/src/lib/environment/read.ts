import { environmentSchema } from "@/lib/environment/schema";

import type { Environment } from "@/lib/environment/schema";

export function readEnvironment(): Environment {
  return environmentSchema.parse(process.env);
}
