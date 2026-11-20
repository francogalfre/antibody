import { buildReplacements, renderTemplate } from "@/lib/setup/template";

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

  return [
    { path: WORKFLOW_PATH, content: renderTemplate(sources.workflow, replacements) },
    { path: CONFIGURATION_PATH, content: renderTemplate(sources.configuration, replacements) },
  ];
}
