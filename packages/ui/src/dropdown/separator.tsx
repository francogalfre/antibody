"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DropdownSeparatorProperties = ComponentProps<typeof DropdownPrimitive.Separator>;

export function DropdownSeparator({ className, ...properties }: DropdownSeparatorProperties) {
  return (
    <DropdownPrimitive.Separator
      className={mergeClassNames("my-1 h-px bg-line", className)}
      {...properties}
    />
  );
}
