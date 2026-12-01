import { describe, expect, test } from "bun:test";

import { pickKeyRow } from "@/lib/keys/pick";

const SHARED = { id: "shared", repositoryId: null };
const OWN = { id: "own", repositoryId: "repository-a" };
const OTHER = { id: "other", repositoryId: "repository-b" };

describe("key selection", () => {
  test("the repository key wins over the shared key", () => {
    expect(pickKeyRow([SHARED, OWN], "repository-a")?.id).toBe("own");
  });

  test("a repository without its own key falls back to the shared key", () => {
    expect(pickKeyRow([SHARED, OTHER], "repository-a")?.id).toBe("shared");
  });

  test("the key of another repository is never used", () => {
    expect(pickKeyRow([OTHER], "repository-a")).toBeNull();
  });

  test("without a repository only the shared key counts", () => {
    expect(pickKeyRow([OWN, SHARED], null)?.id).toBe("shared");
  });
});
