"use client";

import { AnimatePresence, MotionConfig, motion } from "motion/react";
import { Tooltip as TooltipPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";
import { FEEDBACK_TRANSITION } from "@antibody/ui/motion";
import { useTooltipOpen } from "@antibody/ui/tooltip/context";

import type { ComponentProps } from "react";

type TooltipContentProperties = Omit<
  ComponentProps<typeof TooltipPrimitive.Content>,
  "asChild" | "forceMount"
>;

const HIDDEN = { opacity: 0, scale: 0.96 } as const;
const SHOWN = { opacity: 1, scale: 1 } as const;

export function TooltipContent({
  className,
  children,
  sideOffset = 6,
  ...properties
}: TooltipContentProperties) {
  const isOpen = useTooltipOpen();

  return (
    <MotionConfig reducedMotion="user">
      <AnimatePresence>
        {isOpen ? (
          <TooltipPrimitive.Portal forceMount>
            <TooltipPrimitive.Content asChild forceMount sideOffset={sideOffset} {...properties}>
              <motion.div
                className={mergeClassNames(
                  "z-50 rounded-control border border-line-strong bg-surface px-3 py-1.5 text-[13px] text-bone",
                  className,
                )}
                initial={HIDDEN}
                animate={SHOWN}
                exit={HIDDEN}
                transition={FEEDBACK_TRANSITION}
              >
                {children}
              </motion.div>
            </TooltipPrimitive.Content>
          </TooltipPrimitive.Portal>
        ) : null}
      </AnimatePresence>
    </MotionConfig>
  );
}
