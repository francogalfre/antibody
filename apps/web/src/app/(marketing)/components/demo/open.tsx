"use client";

import { motion } from "motion/react";

import { FRAME_VARIANTS } from "@/app/(marketing)/components/demo/frame";
import { Avatar } from "@/app/(marketing)/components/github/avatar";
import { DiffFileCard } from "@/app/(marketing)/components/github/diff";
import { PullRequestHeader } from "@/app/(marketing)/components/github/header";
import { PATCH_BOT, PATCH_EVIDENCE_REFERENCES, PATCH_FILES } from "@/app/(marketing)/lib/patch";

export function OpenPanel() {
  return (
    <motion.article
      variants={FRAME_VARIANTS}
      className="h-full overflow-hidden rounded-2xl border border-gh-border bg-gh-canvas font-github text-gh-fg"
    >
      <PullRequestHeader />
      <div className="flex gap-3 p-4">
        <Avatar author={PATCH_BOT} />
        <div className="min-w-0 flex-1 rounded-md border border-gh-border text-[14px] leading-[21px]">
          <div className="border-b border-gh-border bg-gh-subtle px-4 py-2 text-gh-muted">
            <span className="font-semibold text-gh-fg">antibody</span> commented
          </div>
          <div className="space-y-2 px-4 py-3">
            <p>
              <span className="font-semibold">Evidence.</span> The same comment on 5 pull requests
              in 3 weeks:{" "}
              {PATCH_EVIDENCE_REFERENCES.map((reference) => (
                <span key={reference} className="mr-2 text-gh-blue">
                  {reference}
                </span>
              ))}
            </p>
            <p>
              <span className="font-semibold">Fix.</span> no-console is now an error. One line added
              to .claude/rules/logging.md.
            </p>
            <p>
              <span className="font-semibold">Cost.</span> USD 0.04. Reviewer approved. Antibody
              never merges.
            </p>
          </div>
        </div>
      </div>
      <div className="flex flex-col gap-4 px-4 pb-4">
        {PATCH_FILES.map((file) => (
          <DiffFileCard key={file.path} file={file} />
        ))}
      </div>
    </motion.article>
  );
}
