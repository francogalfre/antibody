"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type DropdownProperties = ComponentProps<typeof DropdownPrimitive.Root>;

export function Dropdown(properties: DropdownProperties) {
  return <DropdownPrimitive.Root {...properties} />;
}
