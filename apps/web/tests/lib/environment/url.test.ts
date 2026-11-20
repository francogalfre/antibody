import { describe, expect, test } from "bun:test";

import { ACTION_REFERENCE_PATTERN } from "@/lib/environment/schema";
import { isSecureUrl } from "@/lib/environment/url";

describe("secure url", () => {
  test("https is accepted in production", () => {
    expect(isSecureUrl("https://antibody.example/diagnose", true)).toBe(true);
  });

  test("plain http is rejected in production", () => {
    expect(isSecureUrl("http://antibody.example", true)).toBe(false);
  });

  test("http localhost is rejected in production", () => {
    expect(isSecureUrl("http://localhost:8080", true)).toBe(false);
  });

  test("http localhost is accepted outside production", () => {
    expect(isSecureUrl("http://localhost:8080", false)).toBe(true);
  });

  test("plain http to another host is rejected outside production", () => {
    expect(isSecureUrl("http://antibody.example", false)).toBe(false);
  });

  test("a value that is not a url is rejected", () => {
    expect(isSecureUrl("not a url", false)).toBe(false);
  });
});

describe("action reference", () => {
  test("a repository pinned to a full sha is accepted", () => {
    expect(ACTION_REFERENCE_PATTERN.test(`acme/antibody@${"a".repeat(40)}`)).toBe(true);
  });

  test("an action inside a folder of the repository is accepted", () => {
    expect(ACTION_REFERENCE_PATTERN.test(`acme/antibody/apps/action@${"a".repeat(40)}`)).toBe(true);
  });

  test("a tag is rejected", () => {
    expect(ACTION_REFERENCE_PATTERN.test("acme/antibody@v1")).toBe(false);
  });

  test("a short sha is rejected", () => {
    expect(ACTION_REFERENCE_PATTERN.test("acme/antibody@abc1234")).toBe(false);
  });
});
