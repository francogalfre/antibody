"use client";

import { motion } from "motion/react";
import { Tabs as TabsPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";
import { LAYOUT_TRANSITION } from "@antibody/ui/motion";
import { useTabsState } from "@antibody/ui/tabs/context";

import type { ComponentProps } from "react";

type TabsTriggerProperties = ComponentProps<typeof TabsPrimitive.Trigger>;

export function TabsTrigger({ className, children, value, ...properties }: TabsTriggerProperties) {
  const { activeValue, indicatorId } = useTabsState();

  const isActive = activeValue === value;

  return (
    <TabsPrimitive.Trigger
      value={value}
      className={mergeClassNames(
        "relative cursor-pointer whitespace-nowrap pb-3 outline-offset-4 text-[15px] font-medium text-muted transition-colors duration-150 hover:text-bone-bright data-[state=active]:text-bone-bright",
        className,
      )}
      {...properties}
    >
      {children}
      {isActive ? (
        <motion.span
          layoutId={indicatorId}
          transition={LAYOUT_TRANSITION}
          className="absolute inset-x-0 -bottom-px h-px bg-bone-bright"
        />
      ) : null}
    </TabsPrimitive.Trigger>
  );
}
