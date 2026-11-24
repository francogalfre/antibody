"use client";

import { motion } from "motion/react";

import type { ReactNode } from "react";

type FrameProperties = {
  title: string;
  meta: string;
  children: ReactNode;
};

type FrameItemProperties = {
  children: ReactNode;
  className?: string;
};

const REVEAL_EASE = [0.22, 1, 0.36, 1] as const;
const ITEM_DURATION_IN_SECONDS = 0.7;
const ITEM_STAGGER_IN_SECONDS = 0.07;
const ITEM_DELAY_IN_SECONDS = 0.15;
const ITEM_RISE_IN_PIXELS = 12;
const BLUR_IN_PIXELS = 8;

export const FRAME_VARIANTS = {
  hidden: {
    opacity: 0,
    filter: `blur(${BLUR_IN_PIXELS}px)`,
    transition: { duration: 0.3, ease: REVEAL_EASE },
  },
  show: {
    opacity: 1,
    filter: "blur(0px)",
    transition: {
      duration: 0.5,
      ease: REVEAL_EASE,
      delayChildren: ITEM_DELAY_IN_SECONDS,
      staggerChildren: ITEM_STAGGER_IN_SECONDS,
    },
  },
};

export const ITEM_VARIANTS = {
  hidden: { opacity: 0, y: ITEM_RISE_IN_PIXELS, filter: `blur(${BLUR_IN_PIXELS}px)` },
  show: {
    opacity: 1,
    y: 0,
    filter: "blur(0px)",
    transition: { duration: ITEM_DURATION_IN_SECONDS, ease: REVEAL_EASE },
  },
};

export function Frame({ title, meta, children }: FrameProperties) {
  return (
    <motion.div
      variants={FRAME_VARIANTS}
      className="flex h-full flex-col overflow-hidden rounded-2xl border border-line-strong bg-surface ring-1 ring-white/[0.03] ring-inset"
    >
      <div className="flex items-center justify-between gap-4 border-b border-line px-6 py-4 text-[14px]">
        <span className="font-medium text-bone-bright">{title}</span>
        <span className="text-muted">{meta}</span>
      </div>
      <div className="flex flex-1 flex-col gap-6 p-3 md:p-4">{children}</div>
    </motion.div>
  );
}

export function FrameItem({ children, className }: FrameItemProperties) {
  return (
    <motion.div variants={ITEM_VARIANTS} className={className}>
      {children}
    </motion.div>
  );
}
