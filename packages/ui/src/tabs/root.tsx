"use client";

import { MotionConfig } from "motion/react";
import { Tabs as TabsPrimitive } from "radix-ui";
import { useId, useState } from "react";

import { mergeClassNames } from "@antibody/ui/classnames";
import { TabsProvider } from "@antibody/ui/tabs/context";

import type { ComponentProps } from "react";

type TabsProperties = ComponentProps<typeof TabsPrimitive.Root>;

export function Tabs({
  value,
  defaultValue = "",
  onValueChange,
  className,
  ...properties
}: TabsProperties) {
  const [activeValueInternally, setActiveValueInternally] = useState(defaultValue);
  const indicatorId = useId();

  const activeValue = value ?? activeValueInternally;

  function handleValueChange(next: string): void {
    setActiveValueInternally(next);
    onValueChange?.(next);
  }

  return (
    <MotionConfig reducedMotion="user">
      <TabsProvider value={{ activeValue, indicatorId }}>
        <TabsPrimitive.Root
          value={activeValue}
          onValueChange={handleValueChange}
          className={mergeClassNames("grid gap-6", className)}
          {...properties}
        />
      </TabsProvider>
    </MotionConfig>
  );
}
