"use client";

import { motion, useReducedMotion } from "motion/react";
import { useEffect, useRef, useState } from "react";

import { CollectPanel } from "@/app/(marketing)/components/demo/collect";
import { FixPanel } from "@/app/(marketing)/components/demo/fix";
import { GroupPanel } from "@/app/(marketing)/components/demo/group";
import { OpenPanel } from "@/app/(marketing)/components/demo/open";
import { DEMO_STEPS } from "@/app/(marketing)/lib/demo";

import type { KeyboardEvent, ReactNode } from "react";

import type { DemoStepId } from "@/app/(marketing)/lib/demo";

const STEP_DURATION_IN_MILLISECONDS = 7000;
const VISIBLE_THRESHOLD = 0.35;
const NEXT_KEYS = new Set(["ArrowRight", "ArrowDown"]);
const PREVIOUS_KEYS = new Set(["ArrowLeft", "ArrowUp"]);
const HEIGHT_TRANSITION = { duration: 0.6, ease: [0.22, 1, 0.36, 1] } as const;
const INDICATOR_SPRING = { type: "spring", stiffness: 380, damping: 36 } as const;

const PANELS = {
  collect: <CollectPanel />,
  group: <GroupPanel />,
  fix: <FixPanel />,
  open: <OpenPanel />,
} satisfies Record<DemoStepId, ReactNode>;

export function Player() {
  const rootReference = useRef<HTMLDivElement>(null);
  const isReducedMotion = useReducedMotion();
  const [activeIndex, setActiveIndex] = useState(0);
  const [isChosenByUser, setIsChosenByUser] = useState(false);
  const [isPointerInside, setIsPointerInside] = useState(false);
  const [isInView, setIsInView] = useState(false);
  const panelReferences = useRef<(HTMLDivElement | null)[]>([]);
  const [panelHeights, setPanelHeights] = useState<number[]>([]);

  useEffect(() => {
    const root = rootReference.current;

    if (root === null) {
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => setIsInView(entries.some((entry) => entry.isIntersecting)),
      { threshold: VISIBLE_THRESHOLD },
    );

    observer.observe(root);

    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const observer = new ResizeObserver(() => {
      setPanelHeights(panelReferences.current.map((panel) => panel?.offsetHeight ?? 0));
    });

    for (const panel of panelReferences.current) {
      if (panel !== null) {
        observer.observe(panel);
      }
    }

    return () => observer.disconnect();
  }, []);

  const canAutoplay = !isReducedMotion && !isChosenByUser;
  const isRunning = canAutoplay && isInView && !isPointerInside;
  const stepCount = DEMO_STEPS.length;

  function showStep(index: number): void {
    setActiveIndex((index + stepCount) % stepCount);
  }

  function chooseStep(index: number): void {
    setIsChosenByUser(true);
    showStep(index);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>): void {
    const direction = NEXT_KEYS.has(event.key) ? 1 : PREVIOUS_KEYS.has(event.key) ? -1 : 0;

    if (direction === 0) {
      return;
    }

    event.preventDefault();
    chooseStep(activeIndex + direction);
  }

  return (
    <div
      ref={rootReference}
      className="flex flex-col gap-6"
      onMouseEnter={() => setIsPointerInside(true)}
      onMouseLeave={() => setIsPointerInside(false)}
    >
      <div
        role="tablist"
        aria-label="Antibody run, step by step"
        onKeyDown={handleKeyDown}
        className="flex w-fit max-w-full gap-1 overflow-x-auto rounded-full border border-line bg-surface p-1"
      >
        {DEMO_STEPS.map((step, index) => {
          const isActive = index === activeIndex;

          return (
            <button
              key={step.id}
              id={`demo-tab-${step.id}`}
              role="tab"
              type="button"
              aria-selected={isActive}
              aria-controls={`demo-panel-${step.id}`}
              tabIndex={isActive ? 0 : -1}
              onClick={() => chooseStep(index)}
              className={`relative cursor-pointer rounded-full px-4 py-2 text-[14px] font-medium whitespace-nowrap transition-colors duration-300 ${
                isActive ? "text-void" : "text-muted hover:text-bone-bright"
              }`}
            >
              {isActive ? (
                <motion.span
                  layoutId="demo-tab-indicator"
                  transition={INDICATOR_SPRING}
                  className="absolute inset-0 rounded-full bg-bone-bright"
                />
              ) : null}
              <span className="relative">{step.title}</span>
            </button>
          );
        })}
      </div>
      <div className="relative h-px w-full overflow-hidden bg-line">
        <span
          key={`${activeIndex}-${canAutoplay}`}
          aria-hidden="true"
          onAnimationEnd={() => showStep(activeIndex + 1)}
          className={`absolute inset-0 origin-left bg-bone/60 ${canAutoplay ? "animate-progress" : "hidden"}`}
          style={{
            animationDuration: `${STEP_DURATION_IN_MILLISECONDS}ms`,
            animationPlayState: isRunning ? "running" : "paused",
          }}
        />
      </div>
      <motion.div
        initial={false}
        animate={{ height: panelHeights[activeIndex] ?? "auto" }}
        transition={HEIGHT_TRANSITION}
        className="grid overflow-hidden"
      >
        {DEMO_STEPS.map((step, index) => {
          const isActive = index === activeIndex;

          return (
            <motion.div
              key={step.id}
              ref={(element) => {
                panelReferences.current[index] = element;
              }}
              id={`demo-panel-${step.id}`}
              role="tabpanel"
              aria-labelledby={`demo-tab-${step.id}`}
              inert={!isActive}
              initial={isReducedMotion ? "show" : "hidden"}
              animate={isActive ? "show" : "hidden"}
              className={`col-start-1 row-start-1 min-w-0 self-start ${isActive ? "" : "pointer-events-none"}`}
            >
              {PANELS[step.id]}
            </motion.div>
          );
        })}
      </motion.div>
    </div>
  );
}
