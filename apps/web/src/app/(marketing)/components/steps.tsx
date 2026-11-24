"use client";

import { AnimatePresence, motion } from "motion/react";
import { useState } from "react";

import { STEPS } from "@/app/(marketing)/lib/steps";

const REVEAL_EASE = [0.22, 1, 0.36, 1] as const;
const PANEL_TRANSITION = { duration: 0.6, ease: REVEAL_EASE } as const;

export function Steps() {
  const [activeIndex, setActiveIndex] = useState(0);

  return (
    <ol className="flex w-full flex-col rounded-2xl border border-line-strong bg-void p-2 ring-1 ring-white/[0.03] ring-inset">
      {STEPS.map((step, index) => {
        const isActive = index === activeIndex;

        return (
          <li key={step.title}>
            <button
              type="button"
              aria-expanded={isActive}
              onClick={() => setActiveIndex(index)}
              className={`flex w-full cursor-pointer items-start gap-4 rounded-xl px-4 py-4 text-left transition-colors duration-300 ${
                isActive ? "bg-bone/[0.05]" : "hover:bg-bone/[0.03]"
              }`}
            >
              <span
                className={`mt-0.5 text-[13px] tabular-nums transition-colors duration-300 ${
                  isActive ? "text-infection-text" : "text-muted"
                }`}
              >
                0{index + 1}
              </span>
              <span className="min-w-0 flex-1">
                <span
                  className={`block text-[15px] font-medium transition-colors duration-300 ${
                    isActive ? "text-bone-bright" : "text-bone/70"
                  }`}
                >
                  {step.title}
                </span>
                <AnimatePresence initial={false}>
                  {isActive ? (
                    <motion.span
                      key="detail"
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={PANEL_TRANSITION}
                      className="block overflow-hidden"
                    >
                      <span className="mt-1.5 block text-[14px] leading-relaxed text-muted">
                        {step.description}
                      </span>
                      <span className="mt-4 block rounded-lg border border-gh-border bg-gh-canvas px-3 py-2.5 font-github-mono text-[12px] leading-[1.7] text-gh-fg">
                        {step.preview.map((line) => (
                          <span key={line} className="block whitespace-pre text-gh-fg">
                            {line}
                          </span>
                        ))}
                      </span>
                    </motion.span>
                  ) : null}
                </AnimatePresence>
              </span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}
