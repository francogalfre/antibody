import type { SetupChoices, SetupFile } from "@/setup/schema";

export const SETUP_TITLE = "Antibody: add the setup workflow";

const SECRET_NAME = "ANTIBODY_MODEL_KEY";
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
    `Before the first run: set the repository secret ${SECRET_NAME} to a model key with a spending limit. Or leave it unset and the agent job fetches the key saved in Antibody with the GitHub OIDC token. The key is never written to a file.`,
    "",
    "Reply /antibody ignore to dismiss.",
  ].join("\n");
}
