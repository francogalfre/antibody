import { describe, expect, test } from "bun:test";

import { deriveOrganizationId } from "@/lib/organization/identifier";

const UUID_PATTERN = /^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

describe("organization identifier", () => {
  test("the identifier is a version five uuid", () => {
    expect(deriveOrganizationId(42)).toMatch(UUID_PATTERN);
  });

  test("the same account always maps to the same identifier", () => {
    expect(deriveOrganizationId(42)).toBe(deriveOrganizationId(42));
  });

  test("different accounts map to different identifiers", () => {
    expect(deriveOrganizationId(42)).not.toBe(deriveOrganizationId(43));
  });
});
