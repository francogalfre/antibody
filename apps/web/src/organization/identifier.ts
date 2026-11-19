import { createHash } from "node:crypto";

const NAMESPACE = "6ba7b810-9dad-11d1-80b4-00c04fd430c8";
const VERSION_FIVE_MASK = 0x50;
const VERSION_CLEAR_MASK = 0x0f;
const VARIANT_SET_MASK = 0x80;
const VARIANT_CLEAR_MASK = 0x3f;
const VERSION_BYTE_INDEX = 6;
const VARIANT_BYTE_INDEX = 8;
const UUID_BYTE_LENGTH = 16;
const NAME_PREFIX = "antibody:github-account:";

export function deriveOrganizationId(githubAccountId: number): string {
  const namespaceBytes = Buffer.from(NAMESPACE.replaceAll("-", ""), "hex");
  const nameBytes = Buffer.from(`${NAME_PREFIX}${githubAccountId}`);

  const digest = createHash("sha1").update(namespaceBytes).update(nameBytes).digest();
  const bytes = digest.subarray(0, UUID_BYTE_LENGTH);

  bytes[VERSION_BYTE_INDEX] =
    ((bytes[VERSION_BYTE_INDEX] ?? 0) & VERSION_CLEAR_MASK) | VERSION_FIVE_MASK;
  bytes[VARIANT_BYTE_INDEX] =
    ((bytes[VARIANT_BYTE_INDEX] ?? 0) & VARIANT_CLEAR_MASK) | VARIANT_SET_MASK;

  const hex = bytes.toString("hex");

  return [
    hex.slice(0, 8),
    hex.slice(8, 12),
    hex.slice(12, 16),
    hex.slice(16, 20),
    hex.slice(20),
  ].join("-");
}
