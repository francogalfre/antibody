export type DemoStepId = "collect" | "group" | "fix" | "open";

export type DemoStep = {
  id: DemoStepId;
  title: string;
  description: string;
};

export type CollectedComment = {
  source: string;
  text: string;
  reference: string;
};

export type CommentGroup = {
  label: string;
  count: number;
  isRepeated: boolean;
};

export const DEMO_STEPS: DemoStep[] = [
  { id: "collect", title: "Collect", description: "14 comments from 5 sources, last 90 days." },
  { id: "group", title: "Group", description: "Same mistake, different words, one group." },
  { id: "fix", title: "Fix", description: "The strongest rung of the ladder that works." },
  { id: "open", title: "Open", description: "A small pull request with evidence and cost." },
];

export const COLLECTED_COMMENTS: CollectedComment[] = [
  { source: "CodeRabbit", text: "Remove console.log, use the logger.", reference: "#212" },
  { source: "Copilot", text: "Unused import in settings form.", reference: "#215" },
  { source: "mara-dev", text: "Same as last time. Use the logger.", reference: "#224" },
  { source: "Greptile", text: "Missing await on the orders query.", reference: "#228" },
  { source: "CI", text: "lint: no-unused-vars in jobs/sync.ts", reference: "#229" },
  { source: "Greptile", text: "console.log again. Use @/lib/log.", reference: "#233" },
];

export const COLLECTED_SOURCES = [
  { name: "CodeRabbit", count: 5 },
  { name: "Greptile", count: 3 },
  { name: "Copilot", count: 2 },
  { name: "Reviewers", count: 2 },
  { name: "CI", count: 2 },
];

export const COMMENT_GROUPS: CommentGroup[] = [
  { label: "console.log in app code", count: 5, isRepeated: true },
  { label: "Missing await on database calls", count: 3, isRepeated: false },
  { label: "Unused imports", count: 2, isRepeated: false },
  { label: "One-off comments", count: 4, isRepeated: false },
];

export const GROUP_SCALE = 5;

export type Rung = {
  label: string;
  example: string;
};

export const LADDER_RUNGS: Rung[] = [
  { label: "Type or structure", example: "Forbid ui/ from importing database/." },
  {
    label: "Lint rule",
    example: "no-console as an error, with a message that says how to fix it.",
  },
  { label: "Verification", example: "A check script or an architecture test." },
  { label: "Hook or CI check", example: "Run the linter after every agent edit." },
  { label: "Repository skill", example: "A playbook for a task the repository repeats." },
  { label: "Scoped instruction", example: "A short rule in the folder where the problem lives." },
  { label: "Reviewer config", example: "Silence a comment the team always rejects." },
  { label: "Delete", example: "Remove a rule that does nothing." },
];

export const DEFAULT_RUNG_INDEX = 1;
