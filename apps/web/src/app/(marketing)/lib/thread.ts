import type { Author } from "@/app/(marketing)/lib/author";
import type { DiffFile } from "@/app/(marketing)/lib/diff";

export type ReviewComment = {
  author: Author;
  time: string;
  body: string;
};

export type ReviewPullRequest = {
  number: number;
  title: string;
  file: DiffFile;
  comments: ReviewComment[];
};

const CODERABBIT: Author = {
  name: "coderabbitai",
  role: "bot",
  avatar: "/branding/avatars/coderabbit.png",
  fallback: "initials",
  initials: "CR",
  color: "#f78166",
};

const GREPTILE: Author = {
  name: "greptile-apps",
  role: "bot",
  avatar: "/branding/avatars/greptile.png",
  fallback: "initials",
  initials: "GR",
  color: "#3fb950",
};

const REVIEWER: Author = {
  name: "mara-dev",
  role: "member",
  avatar: null,
  fallback: "identicon",
  initials: "MD",
  color: "#6e40c9",
};

export const REVIEW_PULL_REQUEST: ReviewPullRequest = {
  number: 233,
  title: "Retry failed webhooks",
  file: {
    path: "src/api/webhooks.ts",
    hunk: "@@ -18,3 +18,4 @@ export async function retry",
    oldStart: 18,
    newStart: 18,
    lines: [
      { kind: "context", text: "  const attempt = await send(payload);" },
      { kind: "added", text: "  console.log(attempt.status);" },
      { kind: "context", text: "  return attempt;" },
    ],
  },
  comments: [
    {
      author: CODERABBIT,
      time: "2 hours ago",
      body: "Remove console.log before merging. Use the logger from @/lib/log.",
    },
    {
      author: REVIEWER,
      time: "1 hour ago",
      body: "Same as last time. No console.log in app code, please use the logger.",
    },
    {
      author: GREPTILE,
      time: "12 minutes ago",
      body: "console.log again. This is the 5th pull request with this comment. Use @/lib/log.",
    },
  ],
};
