export const REFRESH_TITLE = "Antibody: update the workflow";

export const REFRESH_BODY = [
  "Replaces the Antibody workflow with the current version.",
  "",
  "The workflow now runs every day at 06:00 UTC and asks Antibody whether to run, so the schedule and the Active switch you save in the dashboard take effect without another pull request. The jobs after the agent job are skipped when the repository is inactive or the schedule does not match.",
  "",
  "Secrets, variables and the environment are unchanged.",
].join("\n");
