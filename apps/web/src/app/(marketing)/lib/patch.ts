import type { Author } from "@/app/(marketing)/lib/author";
import type { DiffFile } from "@/app/(marketing)/lib/diff";

export type PatchTab = {
  label: string;
  count: number | null;
  isActive: boolean;
};

export const PATCH_TITLE = "Antibody: use the logger in apps";
export const PATCH_NUMBER = 241;
export const PATCH_AUTHOR = "antibody";
export const PATCH_BRANCH = "antibody/use-the-logger";
export const PATCH_BASE = "main";
export const PATCH_OPENED_TIME = "2 minutes ago";

export const PATCH_BOT: Author = {
  name: "antibody",
  role: "bot",
  avatar: null,
  fallback: "initials",
  initials: "A",
  color: "#d7261e",
};

export const PATCH_EVIDENCE_REFERENCES = ["#212", "#219", "#224", "#230", "#233"];

export const PATCH_TABS: PatchTab[] = [
  { label: "Conversation", count: 1, isActive: true },
  { label: "Commits", count: 1, isActive: false },
  { label: "Checks", count: 3, isActive: false },
  { label: "Files changed", count: 2, isActive: false },
];

export const PATCH_FILES: DiffFile[] = [
  {
    path: "oxlint.json",
    hunk: "@@ -7,4 +7,4 @@",
    oldStart: 7,
    newStart: 7,
    lines: [
      { kind: "context", text: '  "rules": {' },
      { kind: "removed", text: '    "no-console": "off",' },
      { kind: "added", text: '    "no-console": "error",' },
      { kind: "context", text: "  }" },
    ],
  },
  {
    path: ".claude/rules/logging.md",
    hunk: "@@ -0,0 +1,2 @@",
    oldStart: 0,
    newStart: 1,
    lines: [
      { kind: "added", text: "# Logging" },
      { kind: "added", text: "Use logger from @/lib/log. Never console.log." },
    ],
  },
];
