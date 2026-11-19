export type Step = {
  title: string;
  description: string;
};

export const STEPS: Step[] = [
  {
    title: "Install the GitHub App",
    description:
      "Choose the repositories. Antibody lists only the ones you can read and detects the reviewers, linters, hooks and agent files already there.",
  },
  {
    title: "Read the free diagnosis",
    description:
      "A harness score, the checks that fail, and the five problems reviewers repeated most in 90 days, each with links to the comments.",
  },
  {
    title: "Merge the setup pull request",
    description:
      "Antibody opens one pull request with the workflow and .antibody/config.yml. It runs in your CI with your model key.",
  },
  {
    title: "Watch the problems stop",
    description:
      "Every few days, one small pull request per recurring problem, with the evidence and the reasoning. The dashboard shows whether each one worked.",
  },
];
