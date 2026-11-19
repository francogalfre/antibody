import { environmentSchema } from "@/environment/schema";

import type { Environment } from "@/environment/schema";

export function readEnvironment(): Environment {
  return environmentSchema.parse(process.env);
}
