import { buildScheduleCron } from "@/lib/schedule/cron";
import { buildReplacements, removeScheduleTrigger, renderTemplate } from "@/lib/setup/template";

import type { SetupChoices, SetupDeployment, SetupFile } from "@/lib/setup/schema";
import type { TemplateSources } from "@/lib/setup/source";

export const WORKFLOW_PATH = ".github/workflows/antibody.yml";
export const CONFIGURATION_PATH = ".antibody/config.yml";

export function buildSetupFiles(
  choices: SetupChoices,
  sources: TemplateSources,
  deployment: SetupDeployment,
): SetupFile[] {
  const replacements = buildReplacements(choices, deployment);
  const isManual =
    buildScheduleCron({ kind: choices.scheduleKind, weekday: choices.scheduleWeekday }) === null;
  const workflow = renderTemplate(sources.workflow, replacements);

  return [
    { path: WORKFLOW_PATH, content: isManual ? removeScheduleTrigger(workflow) : workflow },
    { path: CONFIGURATION_PATH, content: renderTemplate(sources.configuration, replacements) },
  ];
}
