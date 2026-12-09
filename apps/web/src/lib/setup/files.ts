import { buildReplacements, buildWorkflowReplacements, renderTemplate } from "@/lib/setup/template";

import type { SetupChoices, SetupDeployment, SetupFile } from "@/lib/setup/schema";
import type { TemplateSources } from "@/lib/setup/source";

export const WORKFLOW_PATH = ".github/workflows/antibody.yml";
export const CONFIGURATION_PATH = ".antibody/config.yml";

export function buildWorkflowFile(workflow: string, deployment: SetupDeployment): SetupFile {
  return {
    path: WORKFLOW_PATH,
    content: renderTemplate(workflow, buildWorkflowReplacements(deployment)),
  };
}

export function buildSetupFiles(
  choices: SetupChoices,
  sources: TemplateSources,
  deployment: SetupDeployment,
): SetupFile[] {
  const replacements = buildReplacements(choices, deployment);

  return [
    buildWorkflowFile(sources.workflow, deployment),
    { path: CONFIGURATION_PATH, content: renderTemplate(sources.configuration, replacements) },
  ];
}
