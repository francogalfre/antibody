import { Avatar } from "@/app/(marketing)/components/github/avatar";

import type { Author, AuthorRole } from "@/app/(marketing)/lib/author";

type CommentProperties = {
  author: Author;
  time: string;
  body: string;
};

const ROLE_LABELS = { bot: "bot", member: "Member" } satisfies Record<AuthorRole, string>;

export function Comment({ author, time, body }: CommentProperties) {
  return (
    <div className="flex gap-3 p-4">
      <Avatar author={author} />
      <div className="min-w-0 flex-1 overflow-hidden rounded-md border border-gh-border">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 border-b border-gh-border bg-gh-subtle px-4 py-2 text-[14px] text-gh-muted">
          <span className="font-semibold text-gh-fg">{author.name}</span>
          <span className="rounded-full border border-gh-button-border px-[7px] text-[12px] leading-[18px] font-medium">
            {ROLE_LABELS[author.role]}
          </span>
          <span>commented {time}</span>
        </div>
        <p className="bg-gh-canvas px-4 py-3 text-[14px] leading-[21px] text-gh-fg">{body}</p>
      </div>
    </div>
  );
}
