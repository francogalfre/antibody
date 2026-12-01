import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import path from "node:path";

import { buildReplacements, removeScheduleTrigger, renderTemplate } from "@/lib/setup/template";

import type { SetupChoices } from "@/lib/setup/schema";

const TEMPLATE_DIRECTORY = path.resolve(import.meta.dirname, "../../../../action/template");

const CHOICES: SetupChoices = {
  owner: "acme",
  name: "shop",
  agents: ["claude_code", "codex"],
  scheduleKind: "weekly",
  scheduleWeekday: 3,
  modelProvider: "openrouter",
  modelPreset: "balanced",
  budgetInDollars: 1.5,
  isTrialEnabled: true,
  isStatisticsOptedIn: false,
};

const DEPLOYMENT = { actionReference: "acme/antibody@v1", apiUrl: "https://antibody.example" };

function readTemplate(fileName: string): string {
  return readFileSync(path.join(TEMPLATE_DIRECTORY, fileName), "utf8");
}

describe("template rendering", () => {
  test("the workflow template renders with no placeholder left", () => {
    const rendered = renderTemplate(
      readTemplate("workflow.yml"),
      buildReplacements(CHOICES, DEPLOYMENT),
    );

    expect(rendered).not.toContain("__ANTIBODY_");
    expect(rendered).toContain('cron: "0 6 * * 3"');
    expect(rendered).toContain("uses: acme/antibody@v1");
  });

  test("the configuration template carries the form choices", () => {
    const rendered = renderTemplate(
      readTemplate("config.yml"),
      buildReplacements(CHOICES, DEPLOYMENT),
    );

    expect(rendered).toContain("supported_agents: [claude_code, codex]");
    expect(rendered).toContain("frequency_in_days: 7");
    expect(rendered).toContain("budget_in_dollars_per_run: 1.5");
    expect(rendered).toContain("is_trial_enabled: true");
  });

  test("the api url placeholder is replaced with the deployed origin", () => {
    const rendered = renderTemplate(
      "url: __ANTIBODY_API_URL__",
      buildReplacements(CHOICES, DEPLOYMENT),
    );

    expect(rendered).toBe("url: https://antibody.example");
  });

  test("a placeholder without a replacement is rejected", () => {
    expect(() => renderTemplate("value: __ANTIBODY_UNKNOWN__", new Map())).toThrow();
  });

  test("a daily schedule runs every day", () => {
    const rendered = renderTemplate(
      readTemplate("workflow.yml"),
      buildReplacements({ ...CHOICES, scheduleKind: "daily" }, DEPLOYMENT),
    );

    expect(rendered).toContain('cron: "0 6 * * *"');
  });

  test("a manual schedule writes no cron at all", () => {
    const manual = { ...CHOICES, scheduleKind: "manual" } as const;
    const rendered = removeScheduleTrigger(
      renderTemplate(readTemplate("workflow.yml"), buildReplacements(manual, DEPLOYMENT)),
    );

    expect(rendered).toContain("on:\n  workflow_dispatch:\n");
    expect(rendered).not.toContain("cron");
    expect(rendered).not.toContain("schedule:");
  });

  test("no schedule ever uses a step in the day of month field", () => {
    for (const scheduleKind of ["daily", "weekly", "manual"] as const) {
      const rendered = renderTemplate(
        readTemplate("workflow.yml"),
        buildReplacements({ ...CHOICES, scheduleKind }, DEPLOYMENT),
      );

      expect(rendered).not.toContain("*/");
    }
  });

  test("the publish job may write contents and pull requests", () => {
    const workflow = readTemplate("workflow.yml");
    const publish = workflow.slice(workflow.indexOf("  publish:"));

    expect(publish).toContain("contents: write");
    expect(publish).toContain("pull-requests: write");
  });
});
