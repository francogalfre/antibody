export type Step = {
  title: string;
  description: string;
  preview: string[];
};

export const STEPS: Step[] = [
  {
    title: "Install the GitHub App",
    description: "Pick the repositories. Nothing runs yet.",
    preview: ["Repositories", "[x] acme/api", "[x] acme/web", "[ ] acme/docs"],
  },
  {
    title: "Read the free diagnosis",
    description: "Your harness score and the comments repeated most.",
    preview: [
      "Harness score   62 / 100",
      "console.log in app code   x5",
      "Missing await on queries   x3",
    ],
  },
  {
    title: "Merge the setup pull request",
    description: "One workflow file. It runs in your CI with your own model key.",
    preview: [
      ".github/workflows/antibody.yml",
      "- uses: antibody/action",
      "  with:",
      "    model-key: ${{ secrets.MODEL_KEY }}",
    ],
  },
];
