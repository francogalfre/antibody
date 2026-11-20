import { readFile } from "node:fs/promises";
import path from "node:path";

const TEMPLATE_DIRECTORY = path.resolve(process.cwd(), "..", "action", "template");

export type TemplateSources = {
  workflow: string;
  configuration: string;
};

export async function readTemplateSources(): Promise<TemplateSources> {
  const workflow = await readFile(path.join(TEMPLATE_DIRECTORY, "workflow.yml"), "utf8");
  const configuration = await readFile(path.join(TEMPLATE_DIRECTORY, "config.yml"), "utf8");

  return { workflow, configuration };
}
