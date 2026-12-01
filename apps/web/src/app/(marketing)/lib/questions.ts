export type Question = {
  id: string;
  question: string;
  answer: string;
};

export const QUESTIONS: Question[] = [
  {
    id: "source",
    question: "Does my source code leave the repository?",
    answer:
      "No. The engine runs in your own CI. The free diagnosis reads harness files, manifests and review comments through the GitHub API and stores none of them.",
  },
  {
    id: "merge",
    question: "Will Antibody merge anything by itself?",
    answer:
      "No. It opens pull requests and stops. Workflow files and product code are never touched.",
  },
  {
    id: "cost",
    question: "What does a run cost?",
    answer:
      "You set a budget per run, and the run stops when it is spent. Each run reports its cost to the cent on the dashboard.",
  },
  {
    id: "tools",
    question: "Which tools does it work with?",
    answer:
      "It reads comments from CodeRabbit, Greptile, Copilot, people and CI, and writes for Claude Code, Codex, Cursor, Pi and Copilot.",
  },
];
