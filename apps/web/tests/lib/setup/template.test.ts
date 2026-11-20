import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import path from "node:path";

import { buildCronSchedule, buildReplacements, renderTemplate } from "@/lib/setup/template";

import type { SetupChoices } from "@/lib/setup/schema";

const TEMPLATE_DIRECTORY = path.resolve(import.meta.dirname, "../../../../action/template");

const CHOICES: SetupChoices = {
  owner: "acme",
  name: "shop",
  agents: ["claude_code", "codex"],
  frequencyInDays: 3,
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
    expect(rendered).toContain('cron: "0 6 */3 * *"');
    expect(rendered).toContain("uses: acme/antibody@v1");
  });

  test("the configuration template carries the form choices", () => {
    const rendered = renderTemplate(
      readTemplate("config.yml"),
      buildReplacements(CHOICES, DEPLOYMENT),
    );

    expect(rendered).toContain("supported_agents: [claude_code, codex]");
    expect(rendered).toContain("frequency_in_days: 3");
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

  test("a daily frequency uses a daily schedule", () => {
    expect(buildCronSchedule(1)).toBe("0 6 * * *");
  });
});
