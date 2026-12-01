import { describe, expect, test } from "bun:test";

import { buildPullRequestBody } from "@/lib/setup/body";

import type { SetupChoices } from "@/lib/setup/schema";

const CHOICES: SetupChoices = {
  owner: "acme",
  name: "shop",
  agents: ["codex"],
  scheduleKind: "daily",
  scheduleWeekday: 1,
  modelProvider: "openrouter",
  modelPreset: "balanced",
  budgetInDollars: 1,
  isTrialEnabled: false,
  isStatisticsOptedIn: false,
};

describe("setup pull request body", () => {
  test("it tells the user to restrict the agent environment to the default branch", () => {
    const body = buildPullRequestBody(CHOICES, []);

    expect(body).toContain("antibody-agent");
    expect(body).toContain("Settings > Environments");
    expect(body).toContain("default branch");
  });

  test("it does not promise comment commands", () => {
    expect(buildPullRequestBody(CHOICES, [])).not.toContain("/antibody");
  });
});
