import { describe, expect, test } from "bun:test";

import { planPullRequestUpdates } from "@/lib/pullrequests/plan";
import { selectPullRequestsToSync, STALE_AFTER_IN_MILLISECONDS } from "@/lib/pullrequests/stale";
import { readPullRequestState } from "@/lib/pullrequests/state";

import type { GitHubPullRequestPayload, StoredPullRequest } from "@/lib/pullrequests/schema";

const NOW = new Date("2026-12-09T12:00:00.000Z");

function buildPayload(overrides: Partial<GitHubPullRequestPayload>): GitHubPullRequestPayload {
  return {
    title: "Antibody: use the logger",
    state: "open",
    merged_at: null,
    closed_at: null,
    head: { ref: "antibody/use-the-logger" },
    ...overrides,
  };
}

function buildStored(number: number, state: string, syncedAt: Date | null): StoredPullRequest {
  return { id: `id-${number}`, number, state, syncedAt };
}

describe("pull request state", () => {
  test("an open pull request stays open", () => {
    expect(readPullRequestState(buildPayload({}))).toBe("open");
  });

  test("a closed pull request with a merge date is merged", () => {
    const payload = buildPayload({ state: "closed", merged_at: "2026-12-08T10:00:00Z" });

    expect(readPullRequestState(payload)).toBe("merged");
  });

  test("a closed pull request without a merge date is closed", () => {
    expect(readPullRequestState(buildPayload({ state: "closed" }))).toBe("closed");
  });
});

describe("pull requests to sync", () => {
  test("a pull request never synced is selected whatever its state", () => {
    const selected = selectPullRequestsToSync([buildStored(1, "merged", null)], NOW);

    expect(selected.map((pullRequest) => pullRequest.number)).toEqual([1]);
  });

  test("an open pull request is selected only after the cache window", () => {
    const fresh = new Date(NOW.getTime() - STALE_AFTER_IN_MILLISECONDS + 1000);
    const old = new Date(NOW.getTime() - STALE_AFTER_IN_MILLISECONDS - 1000);

    const selected = selectPullRequestsToSync(
      [buildStored(1, "open", fresh), buildStored(2, "open", old)],
      NOW,
    );

    expect(selected.map((pullRequest) => pullRequest.number)).toEqual([2]);
  });

  test("a synced merged pull request is never read again", () => {
    const old = new Date(NOW.getTime() - STALE_AFTER_IN_MILLISECONDS * 100);

    expect(selectPullRequestsToSync([buildStored(1, "merged", old)], NOW)).toEqual([]);
  });
});

describe("pull request updates", () => {
  test("each payload becomes an update with state, title, branch and dates", async () => {
    const payloads = new Map([
      [
        1,
        buildPayload({
          state: "closed",
          merged_at: "2026-12-08T10:00:00Z",
          closed_at: "2026-12-08T10:00:00Z",
        }),
      ],
      [2, buildPayload({ title: "Antibody: other" })],
    ]);

    const updates = await planPullRequestUpdates(
      async (number) => payloads.get(number) ?? buildPayload({}),
      [buildStored(1, "open", null), buildStored(2, "open", null)],
      NOW,
    );

    expect(updates[0]).toEqual({
      id: "id-1",
      title: "Antibody: use the logger",
      branch: "antibody/use-the-logger",
      state: "merged",
      mergedAt: new Date("2026-12-08T10:00:00Z"),
      closedAt: new Date("2026-12-08T10:00:00Z"),
      syncedAt: NOW,
    });
    expect(updates[1]?.title).toBe("Antibody: other");
    expect(updates[1]?.state).toBe("open");
    expect(updates[1]?.mergedAt).toBeNull();
  });
});
