"use client";

import { motion } from "motion/react";

import { Frame, FrameItem } from "@/app/(marketing)/components/demo/frame";
import { COMMENT_GROUPS, GROUP_SCALE } from "@/app/(marketing)/lib/demo";

const BAR_EASE = [0.22, 1, 0.36, 1] as const;
const BAR_DURATION_IN_SECONDS = 1.1;

const BAR_VARIANTS = {
  hidden: { scaleX: 0 },
  show: { scaleX: 1, transition: { duration: BAR_DURATION_IN_SECONDS, ease: BAR_EASE } },
};

export function GroupPanel() {
  return (
    <Frame title="Grouping" meta="4 groups">
      <ul className="flex flex-col">
        {COMMENT_GROUPS.map((group) => (
          <FrameItem key={group.label}>
            <li className="group cursor-default rounded-xl px-4 py-4 transition-colors duration-200 hover:bg-bone/[0.05]">
              <div className="flex items-baseline justify-between gap-4 text-[14px]">
                <span className={group.isRepeated ? "text-bone-bright" : "text-bone/80"}>
                  {group.label}
                </span>
                <span className="text-bone-bright tabular-nums">{group.count}</span>
              </div>
              <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-line">
                <motion.div
                  variants={BAR_VARIANTS}
                  className={`h-full origin-left rounded-full ${group.isRepeated ? "bg-infection" : "bg-bone/40 transition-colors duration-200 group-hover:bg-bone/70"}`}
                  style={{ width: `${(group.count / GROUP_SCALE) * 100}%` }}
                />
              </div>
            </li>
          </FrameItem>
        ))}
      </ul>
      <FrameItem>
        <p className="flex items-center gap-2 px-4 pb-2 text-[14px] text-bone/80">
          <span aria-hidden="true" className="size-2 rounded-full bg-infection" />
          One group repeats. Antibody starts there.
        </p>
      </FrameItem>
    </Frame>
  );
}
