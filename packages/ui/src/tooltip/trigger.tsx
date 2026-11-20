"use client";

import { Tooltip as TooltipPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type TooltipTriggerProperties = ComponentProps<typeof TooltipPrimitive.Trigger>;

export function TooltipTrigger(properties: TooltipTriggerProperties) {
  return <TooltipPrimitive.Trigger {...properties} />;
}
