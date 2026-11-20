"use client";

import { MotionConfig, motion } from "motion/react";
import { Switch as SwitchPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";
import { FEEDBACK_TRANSITION } from "@antibody/ui/motion";

import type { ComponentProps } from "react";

type SwitchProperties = ComponentProps<typeof SwitchPrimitive.Root>;

export function Switch({ className, ...properties }: SwitchProperties) {
  return (
    <MotionConfig reducedMotion="user">
      <SwitchPrimitive.Root
        className={mergeClassNames(
          "inline-flex h-5 w-9 shrink-0 cursor-pointer items-center justify-start rounded-full border border-line-strong p-0.5 transition-colors duration-150 data-[state=checked]:justify-end data-[state=checked]:border-bone-bright data-[state=checked]:bg-bone-bright disabled:cursor-not-allowed disabled:opacity-50",
          className,
        )}
        {...properties}
      >
        <SwitchPrimitive.Thumb asChild>
          <motion.span
            layout
            transition={FEEDBACK_TRANSITION}
            className="block size-3.5 rounded-full bg-bone data-[state=checked]:bg-void"
          />
        </SwitchPrimitive.Thumb>
      </SwitchPrimitive.Root>
    </MotionConfig>
  );
}
