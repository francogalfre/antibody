"use client";

import { Tabs as TabsPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TabsListProperties = ComponentProps<typeof TabsPrimitive.List>;

export function TabsList({ className, ...properties }: TabsListProperties) {
  return (
    <TabsPrimitive.List
      className={mergeClassNames("flex gap-6 border-b border-line", className)}
      {...properties}
    />
  );
}
