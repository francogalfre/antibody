"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type DropdownTriggerProperties = ComponentProps<typeof DropdownPrimitive.Trigger>;

export function DropdownTrigger(properties: DropdownTriggerProperties) {
  return <DropdownPrimitive.Trigger {...properties} />;
}
