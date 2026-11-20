import {
  databaseEnvironmentSchema,
  keyWrapperEnvironmentSchema,
} from "@antibody/database/environment/schema";

import type {
  DatabaseEnvironment,
  KeyWrapperEnvironment,
} from "@antibody/database/environment/schema";

export function readDatabaseEnvironment(): DatabaseEnvironment {
  return databaseEnvironmentSchema.parse(process.env);
}

export function readKeyWrapperEnvironment(): KeyWrapperEnvironment {
  return keyWrapperEnvironmentSchema.parse(process.env);
}
