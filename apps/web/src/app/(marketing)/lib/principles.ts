export type Principle = {
  title: string;
  description: string;
};

export const PRINCIPLES: Principle[] = [
  {
    title: "It runs in your CI",
    description:
      "The engine is a GitHub Action with your model key. Source code never reaches Antibody servers.",
  },
  {
    title: "It never merges",
    description:
      "Every change is a small pull request with the evidence and the reasoning. You review it like any other.",
  },
  {
    title: "It measures itself",
    description:
      "Each pull request is checked against the comments that followed. The dashboard says whether it worked.",
  },
];
