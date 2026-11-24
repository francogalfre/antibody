import { Comment } from "@/app/(marketing)/components/github/comment";
import { DiffTable } from "@/app/(marketing)/components/github/diff";

import type { ReviewPullRequest } from "@/app/(marketing)/lib/thread";

type ReviewCardProperties = {
  pullRequest: ReviewPullRequest;
};

export function ReviewCard({ pullRequest }: ReviewCardProperties) {
  return (
    <article className="overflow-hidden rounded-md border border-gh-border bg-gh-canvas font-github text-gh-fg">
      <header className="flex flex-wrap items-baseline gap-x-2 border-b border-gh-border bg-gh-subtle px-4 py-3 text-[14px]">
        <span className="font-semibold text-gh-fg">{pullRequest.title}</span>
        <span className="text-gh-muted">#{pullRequest.number}</span>
      </header>
      <div className="border-b border-gh-border px-4 py-2 font-github-mono text-[12px] text-gh-muted">
        {pullRequest.file.path}
      </div>
      <DiffTable file={pullRequest.file} />
      <div className="relative">
        <span
          aria-hidden="true"
          className="absolute top-0 bottom-0 left-[31px] w-0.5 bg-gh-border"
        />
        {pullRequest.comments.map((comment) => (
          <div
            key={comment.author.name}
            className="relative border-t border-gh-border first:border-t-0"
          >
            <Comment author={comment.author} time={comment.time} body={comment.body} />
          </div>
        ))}
      </div>
    </article>
  );
}
