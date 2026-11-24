"use client";

import { Frame, FrameItem } from "@/app/(marketing)/components/demo/frame";
import { COLLECTED_COMMENTS, COLLECTED_SOURCES } from "@/app/(marketing)/lib/demo";

const REPEATED_PATTERN = /console\.log|logger/i;

export function CollectPanel() {
  return (
    <Frame title="Collecting" meta="14 comments">
      <ul className="flex flex-col">
        {COLLECTED_COMMENTS.map((comment) => (
          <FrameItem key={comment.reference}>
            <li className="group flex cursor-default items-center gap-4 rounded-xl px-4 py-3 text-[14px] transition-colors duration-200 hover:bg-bone/[0.05]">
              <span
                aria-hidden="true"
                className={`size-1.5 shrink-0 rounded-full transition-colors duration-200 ${
                  REPEATED_PATTERN.test(comment.text)
                    ? "bg-infection"
                    : "bg-bone/25 group-hover:bg-bone/50"
                }`}
              />
              <span className="w-24 shrink-0 font-medium text-bone-bright">{comment.source}</span>
              <span className="min-w-0 flex-1 truncate text-bone/70 transition-colors duration-200 group-hover:text-bone">
                {comment.text}
              </span>
              <span className="text-muted tabular-nums">{comment.reference}</span>
            </li>
          </FrameItem>
        ))}
      </ul>
      <FrameItem>
        <ul className="flex flex-wrap gap-2 px-4 pb-2">
          {COLLECTED_SOURCES.map((source) => (
            <li
              key={source.name}
              className="rounded-full border border-line px-3 py-1 text-[13px] text-bone/80 transition-colors duration-200 hover:border-line-strong hover:text-bone-bright"
            >
              {source.name} <span className="text-bone-bright tabular-nums">{source.count}</span>
            </li>
          ))}
        </ul>
      </FrameItem>
    </Frame>
  );
}
