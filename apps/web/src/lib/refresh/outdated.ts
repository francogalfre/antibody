const SHOULD_RUN_OUTPUT = "outputs.should_run";
const FIXED_CRON = '"0 6 * * *"';
const CRON_PATTERN = /cron: ("[^"\n]*")/;

export function isWorkflowOutdated(workflow: string): boolean {
  if (!workflow.includes(SHOULD_RUN_OUTPUT)) {
    return true;
  }

  const cron = CRON_PATTERN.exec(workflow)?.[1];

  return cron !== undefined && cron !== FIXED_CRON;
}
