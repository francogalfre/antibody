import type { SetupChoices, SetupFile } from "@/lib/setup/schema";

export const SETUP_TITLE = "Antibody: add the setup workflow";

const SECRET_NAME = "ANTIBODY_MODEL_KEY";
const ENVIRONMENT_NAME = "antibody-agent";
const ENVIRONMENT_SETTINGS_PATH =
  "repository Settings > Environments > New environment > name it antibody-agent > Deployment branches and tags > Selected branches and tags > add the default branch";
const PATH_COLUMN_WIDTH = 34;

function countLines(content: string): number {
  return content.trimEnd().split("\n").length;
}

function describeFile(file: SetupFile): string {
  const lineCount = `+${countLines(file.content)} lines`;

  return `  ${file.path.padEnd(PATH_COLUMN_WIDTH)}${lineCount}`;
}

function describeFrequency(frequencyInDays: number): string {
  return frequencyInDays === 1 ? "every day" : `every ${frequencyInDays} days`;
}

export function buildPullRequestBody(choices: SetupChoices, files: SetupFile[]): string {
  const frequency = describeFrequency(choices.frequencyInDays);

  return [
    `Adds the Antibody workflow. It runs ${frequency}, reads review comments and CI failures, and opens one harness pull request per recurring problem. It never merges.`,
    "",
    "Changes",
    ...files.map(describeFile),
    "",
    "Choices",
    `  agents: ${choices.agents.join(", ")}`,
    `  model: ${choices.modelProvider}, ${choices.modelPreset} preset`,
    `  budget: USD ${choices.budgetInDollars} per run`,
    `  trial: ${choices.isTrialEnabled ? "on" : "off"}`,
    "",
    `Before the first run, create the ${ENVIRONMENT_NAME} environment and restrict it to the default branch: ${ENVIRONMENT_SETTINGS_PATH}. Without that restriction the agent job cannot fetch the model key.`,
    "",
    `Then set the repository secret ${SECRET_NAME} to a model key with a spending limit. Or leave it unset and the agent job fetches the key saved in Antibody with the GitHub OIDC token. The key is never written to a file.`,
  ].join("\n");
}
