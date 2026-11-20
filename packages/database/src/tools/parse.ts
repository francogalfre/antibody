import { auditSchema } from "@antibody/contracts/audit";

import type { StoredDetectedTools } from "@antibody/database/schema/repositories";

const detectedToolsSchema = auditSchema["shape"]["detected_tools"];

export function parseDetectedTools(stored: string): StoredDetectedTools {
  return detectedToolsSchema.parse(JSON.parse(stored));
}
