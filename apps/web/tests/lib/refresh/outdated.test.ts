import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import path from "node:path";

import { isWorkflowOutdated } from "@/lib/refresh/outdated";

const CURRENT = readFileSync(
  path.resolve(process.cwd(), "..", "action", "template", "workflow.yml"),
  "utf8",
);

const OLD_WEEKLY = CURRENT.replace('cron: "0 6 * * *"', 'cron: "0 6 * * 3"').replaceAll(
  "outputs.should_run",
  "outputs.other",
);

describe("outdated workflow", () => {
  test("the current template is not outdated", () => {
    expect(isWorkflowOutdated(CURRENT)).toBe(false);
  });

  test("a workflow without the should_run output is outdated", () => {
    expect(isWorkflowOutdated(OLD_WEEKLY)).toBe(true);
  });

  test("a workflow with an old weekly cron is outdated even with the output", () => {
    const withOutput = CURRENT.replace('cron: "0 6 * * *"', 'cron: "0 6 * * 3"');

    expect(isWorkflowOutdated(withOutput)).toBe(true);
  });

  test("a manual workflow with no schedule block and no output is outdated", () => {
    const manual = OLD_WEEKLY.replace(/  schedule:\n    - cron: "[^"\n]*"\n/, "");

    expect(isWorkflowOutdated(manual)).toBe(true);
  });
});
